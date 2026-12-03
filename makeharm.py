import sys
import argparse
import math

import helpers
import sysex

HARMONIC_COUNT = 64
MAX_LEVEL = 127


def get_level(amplitude):
    """Convert amplitude to synth harmonic level value."""
    return math.floor(MAX_LEVEL + (8 * math.log2(abs(amplitude))))


def get_sine_levels():
    """Get list of levels with the first harmonic set 
    to full and the rest to zero."""
    levels = [0] * HARMONIC_COUNT
    levels[0] = MAX_LEVEL
    return levels


def get_saw_levels():
    """Get level for 1/n for each harmonic."""
    levels = []
    for i in range(HARMONIC_COUNT):
        n = i + 1  # harmonic numbers start at 1
        a = 1.0 / float(n)
        #print(n, a)
        level = get_level(a)
        levels.append(level)
    return levels


def get_sqr_levels():
    """Get the sawtooth levels and take out the 
    even harmonics to get square levels."""
    saw_levels = get_saw_levels()
    levels = []
    for i in range(len(saw_levels)):
        n = i + 1
        level = saw_levels[n] if n % 2 != 0 else 0
        levels.append(level)
    return levels


def get_tri_levels():
    """Get levels for amplitude 1/n^2 for each harmonic n."""
    levels = []
    negative = False  # is current harmonic negative?
    for h in range(HARMONIC_COUNT):
        n = h + 1  # harmonic numbers start at 1
        level = 0
        if n % 2 != 0: # using only odd harmonics
            a = 1.0 / float(n * n)
            if negative:
                a = -a
                negative = not negative
            level = get_level(a)
        levels.append(level)
    return levels



LEVELS_FUNC = {
    'sin': get_sine_levels,
    'saw': get_saw_levels,
    'sqr': get_sqr_levels,
    'tri': get_tri_levels
}


def get_harmonic_levels(waveform):
    func = LEVELS_FUNC[waveform]

    # For the standard waveforms, the SOFT and LOUD harmonics
    # are the same, so duplicate them here.
    levels = func()
    return levels * 2


def compute_harmonic(number, waveform_params):
    (a, b, c, xp, d, e, yp) = waveform_params

    x = number * math.pi * xp
    y = number * math.pi * yp

    module1 = 1.0 / math.pow(number, a)
    module2 = math.pow(math.sin(x), b) * math.pow(math.cos(x), c)
    module3 = math.pow(math.sin(y), d) * math.pow(math.cos(y), e)

    # Should we take absolute values of the sinusoids or not?
    result = module1 * module2 * module3
    #print('    compute = {}'.format(result))
    return result


def get_custom_level(harmonic_number, waveform_params, max_level=MAX_LEVEL):
    a_max = 1.0
    a = compute_harmonic(harmonic_number, waveform_params)
    v = math.log(math.fabs(a / a_max), 2.0)
    level = max_level + 8 * v
    if level < 0:
        return 0
    else:
        return math.floor(level)
    

def get_custom_harmonic_levels(params):
    levels = []
    for h in range(HARMONIC_COUNT):
        n = h + 1  # harmonic numbers start at 1
        level = get_custom_level(n, params)
        levels.append(level)
    return levels


TEMPLATES = {
    'init': { 
        'soft': [
            127, 0, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 0, 0
        ],
        'loud': [0] * HARMONIC_COUNT
    },

    "saw-soft": {
        'soft': [
            127, 124, 121, 118, 115, 112, 109, 106,
            103, 100, 97, 94, 91, 88, 85, 82,
            79, 76, 73, 70, 67, 64, 61, 58,
            55, 52, 49, 46, 43, 40, 37, 34,
            31, 28, 25, 22, 19, 16, 13, 10,
            7, 4, 1, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 0, 0
        ],
        'loud': [0] * HARMONIC_COUNT
    },

    "saw-bright": {
        'soft': [
            127, 121, 117, 113, 110, 106, 102, 101,
            100, 99, 98, 97, 96, 95, 94, 93,
            92, 91, 90, 89, 88, 87, 86, 85,
            84, 83, 82, 81, 80, 79, 78, 78,
            78, 77, 77, 77, 76, 76, 76, 75,
            75, 75, 74, 73, 72, 71, 70, 69,
            68, 67, 66, 65, 64, 63, 62, 61,
            60, 59, 58, 57, 56, 55, 54, 53
        ],
        'loud': [0] * HARMONIC_COUNT
    },

    "8+4": {
        'soft': [
            61, 73, 12, 77, 12, 81, 12, 90,
            12, 100, 12, 106, 12, 109, 12, 118,
            12, 12, 12, 118, 12, 12, 12, 114,
            12, 12, 12, 113, 12, 12, 12, 115,
            12, 12, 12, 112, 12, 111, 12, 112,
            12, 106, 12, 109, 12, 109, 12, 105,
            12, 106, 12, 104, 12, 99, 12, 102,
            12, 103, 12, 99, 12, 96, 12, 96
        ],
        'loud': [0] * HARMONIC_COUNT
    },

    'pulse1': {
        'soft': [
            127, 124, 120, 0, 119, 117, 115, 0,
            111, 109, 107, 0, 103, 101, 100, 0,
            98, 97, 96, 0, 94, 93, 91, 0,
            89, 88, 87, 0, 85, 84, 83, 0,
            81, 80, 79, 0, 77, 76, 75, 0,
            73, 72, 71, 0, 69, 68, 67, 0,
            65, 64, 63, 0, 61, 60, 59, 0,
            56, 54, 52, 0, 48, 46, 44, 0
        ],
        'loud': [0] * HARMONIC_COUNT
    },

    'pulse2': {
        'soft': [
            127, 124, 0, 121, 119, 0, 115, 113,
            0, 109, 107, 0, 103, 101, 0, 99,
            98, 0, 96, 95, 0, 93, 91, 0,
            89, 88, 0, 86, 85, 0, 83, 82,
            0, 80, 79, 0, 77, 76, 0, 74,
            73, 0, 71, 70, 0, 68, 67, 0,
            65, 64, 0, 62, 61, 0, 59, 58,
            0, 54, 52, 0, 48, 46, 0, 42
        ],
        'loud': [0] * HARMONIC_COUNT
    },

    'triangle': {
        'soft': [
            127, 0, 85, 0, 47, 0, 20, 0,
            4, 0, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 0, 0
        ],
        'loud': [0] * HARMONIC_COUNT
    },

    'fm-piano': {
        'soft': [
            124, 119, 108, 101, 74, 60, 46, 42,
            0, 0, 0, 0, 0, 111, 0, 117,
            0, 0, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 98, 0, 110, 0,
            0, 0, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 0, 0
        ],
        'loud': [0] * HARMONIC_COUNT
    },

    'stage-piano': {
        'soft': [
            115, 127, 120, 100, 98, 84, 81, 74,
            55, 0, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 85, 72, 29, 71, 0,
            0, 0, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 0, 0
        ],        
        'loud': [0] * HARMONIC_COUNT
    },

    'vibes': {
        'soft': [
            127, 0, 0, 115, 0, 0, 0, 0,
            0, 0, 103, 0, 0, 0, 0, 0,
            0, 0, 106, 0, 0, 0, 0, 0,
            0, 106, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 0, 0,
            100, 0, 0, 0, 0, 0, 0, 0,
            72, 0, 0, 0, 0, 0, 0, 60,
            0, 0, 0, 0, 0, 0, 0, 31
        ],
        'loud': [0] * HARMONIC_COUNT
    },

    'clavi': {
        'soft': [
            53, 110, 127, 123, 120, 108, 92, 102,
            109, 114, 115, 113, 105, 98, 95, 95,
            101, 104, 98, 93, 57, 51, 22, 87,
            101, 104, 106, 98, 80, 96, 79, 67,
            61, 48, 22, 22, 22, 22, 22, 22,
            22, 22, 22, 67, 62, 95, 92, 96,
            87, 91, 91, 91, 91, 84, 57, 45,
            24, 24, 24, 24, 24, 27, 34, 27
        ],
        'loud': [0] * HARMONIC_COUNT
    },

    'bells1': {
        'soft': [
            127, 0, 0, 0, 120, 0, 0, 0,
            105, 0, 0, 0, 102, 0, 0, 0,
            97, 0, 0, 0, 89, 0, 0, 0,
            0, 0, 0, 0, 78, 0, 0, 0,
            64, 0, 0, 0, 0, 0, 0, 0
        ],
        'loud': [0] * HARMONIC_COUNT
    },

    'bells2': {
        'soft': [
            119, 0, 0, 127, 0, 0, 0, 0,
            0, 0, 127, 0, 0, 0, 0, 0,
            0, 0, 119, 0, 0, 0, 0, 0,
            0, 96, 0, 0, 0, 0, 0, 0,
            0, 87, 0, 0, 0, 0, 0, 0,
            83, 0, 0, 0, 0, 0, 0, 0,
            71, 0, 0, 0, 0, 0, 0, 42,
            0, 0, 0, 0, 0, 0, 0, 0
        ],
        'loud': [0] * HARMONIC_COUNT
    },

    'synthbass': {
        'soft': [
            127, 121, 116, 90, 85, 103, 92, 96,
            0, 89, 86, 93, 85, 0, 91, 73,
            90, 0, 51, 78, 92, 81, 0, 83,
            90, 88, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 0, 0
        ],
        'loud': [0] * HARMONIC_COUNT
    }
}

class TemplateError(Exception):
    pass

def get_template_harmonic_levels(name):
    if name not in TEMPLATES:
        raise TemplateError(f'no template with the name "{name}" found')

    template = TEMPLATES[name]

    assert len(template['soft']) == HARMONIC_COUNT
    assert len(template['loud']) == HARMONIC_COUNT

    result = []
    for level in template['soft']:
        result.append(level)
    for level in template['loud']:
        result.append(level)

    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(
        description='Generate harmonic levels for various waveforms as System Exclusive files')

    # Either standard waveform or custom parameters
    waveform_group = parser.add_mutually_exclusive_group()
    waveform_group.add_argument('-w', dest='waveform', action='store',
                        help='Waveform',
                        choices=['sin', 'saw', 'sqr', 'tri'])
    waveform_group.add_argument('-u', dest='custom', action='store',
                                type=str, help='Custom waveform parameters, comma-separated (a,b,c,xp,d,e,yp)')

    template_names = ', '.join(TEMPLATES.keys())
    waveform_group.add_argument('-d', dest='diver', action='store',
                                type=str, help=f'SoundDiver harmonic template name ({template_names})')
    
    parser.add_argument('-c', type=int, dest='channel', action='store', 
                        default=1, help='MIDI channel (1...16)')
    parser.add_argument('-s', type=int, dest='source_number', action='store', 
                        default=1, help='Source number (1...6)')
    parser.add_argument('-o', dest='outfile', action='store', help='Output System Exclusive file name')
    args = parser.parse_args()

    channel = args.channel
    if channel < 1 or channel > 16:
        print(f'MIDI channel must be between 1 and 16 (was {channel})')
        sys.exit(-1)
    else:
        print(f'MIDI channel: {channel}')

    source_number = args.source_number
    if source_number < 1 or source_number > 6:
        print(f'Source number must be between 1 and 6 (was {source_number}')
        sys.exit(-1)
    else:
        print(f'Source number: {source_number}')

    levels = []
    if args.waveform:
        levels = get_harmonic_levels(args.waveform)
    elif args.custom:
        params = [float(x) for x in args.custom.split(',')]
        levels = get_custom_harmonic_levels(tuple(params))
    elif args.diver:
        levels = get_template_harmonic_levels(args.diver)
    else:
        print('No harmonic levels specified', file=sys.stderr)
        sys.exit(1)

    messages = []

    group_num = 0  # start with the SOFT group
    for i, h in enumerate(levels):
        if i >= HARMONIC_COUNT:
            group_num = 1  # the last 64 are the LOUD group

        hc = HARMONIC_COUNT + group_num

        message = bytearray([
            sysex.SYSEX_START,
            sysex.KAWAI_ID,
            channel - 1,  # adjust to 0...15
            0x10, # function number
            group_num, # group number
            0x0a, # machine number
            0x02, # "Single Tone ADD Wave Parameter"
            hc,
            source_number - 1, # 00h...05h
            i, 0, 0, h,
            sysex.SYSEX_END
        ])

        messages.append(message)

    all_message_data = bytearray()
    for message in messages:
        all_message_data.extend(message)

    if args.outfile:
        helpers.write_file_data(args.outfile, bytes(all_message_data))
    else:
        print('SOFT: ', levels[:HARMONIC_COUNT])
        print('LOUD: ', levels[HARMONIC_COUNT:])
