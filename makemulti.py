import sys
import os
import argparse

import helpers
import multi
from effect import EffectType, Effect, EffectSettings, EffectAlgorithm
from sysex import SYSEX_START, SYSEX_END, KAWAI_ID
from descriptors import DESCRIPTORS

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Make a new multi/combi file for Kawai K5000 in System Exclusive format')
    parser.add_argument('-c', type=int, dest='channel', action='store', default=1, help='MIDI channel (1...16)')
    parser.add_argument('-i', type=int, dest='instrument', action='store', default=1, help='Multi/combi instrument number')
    parser.add_argument('-o', dest='outfile', action='store', help='Output file name')
    args = parser.parse_args()

    channel = args.channel
    channel_descriptor = DESCRIPTORS['channel']
    if channel < channel_descriptor.min_value or channel > channel_descriptor.max_value:
        print(f'MIDI channel must be between {channel_descriptor.min_value}...{channel_descriptor.max_value} (was {channel})')
        sys.exit(-1)
    else:
        print(f'MIDI channel: {channel}')

    instrument = args.instrument
    if instrument < 1 or instrument > 64:
        print(f'Instrument number must be between 1 and 64 (was {instrument})')
        sys.exit(-1)
    else:
        print(f'Instrument number: {channel}')

    header = bytearray([SYSEX_START, KAWAI_ID, 0x00, 0x20, 0x00, 0x0A, 0x20, 0x00])
    header[2] = DESCRIPTORS['channel'].encode(channel)
    header[7] = instrument - 1

    message = bytearray()
    message += header

    effect_settings = EffectSettings(
        algorithm=EffectAlgorithm(1),
        reverb=Effect(
            effect_type=EffectType(0),
            dry_wet=0,
            param1=0,
            param2=0,
            param3=0,
            param4=0
        ),
        effect1=Effect(
            effect_type=EffectType(0),
            dry_wet=0,
            param1=0,
            param2=0,
            param3=0,
            param4=0
        ),
        effect2=Effect(
            effect_type=EffectType(0),
            dry_wet=0,
            param1=0,
            param2=0,
            param3=0,
            param4=0
        ),
        effect3=Effect(
            effect_type=EffectType(0),
            dry_wet=0,
            param1=0,
            param2=0,
            param3=0,
            param4=0
        ),
        effect4=Effect(
            effect_type=EffectType(0),
            dry_wet=0,
            param1=0,
            param2=0,
            param3=0,
            param4=0
        ),
        geq=[0, 0, 0, 0, 0, 0, 0])

    multi_patch = multi.MultiPatch(
        checksum=0x00,  # don't care at this point
        common=multi.Common(
            effect_settings=effect_settings,
            name='NewMulti',
            volume=100,
            mutes=[False, False, True, True],
            control1=multi.Control(
                source=1,
                destination=1,
                depth=0
            ),
            control2=multi.Control(
                source=1,
                destination=1,
                depth=0
            )
        ),
        sections=[
            multi.Section(
                instrument=100,
                volume=100,
                pan=0,
                effect_path=1,
                transpose=0,
                tune=0,
                zone=(0, 127),
                vel_sw=multi.VelocitySwitching(
                    sw_type=0,
                    amount=0
                ),
                receive_channel=1
            ),
            multi.Section(
                instrument=100,
                volume=100,
                pan=0,
                effect_path=1,
                transpose=0,
                tune=0,
                zone=(0, 127),
                vel_sw=multi.VelocitySwitching(
                    sw_type=0,
                    amount=0
                ),
                receive_channel=2
            ),
            multi.Section(
                instrument=100,
                volume=100,
                pan=0,
                effect_path=1,
                transpose=0,
                tune=0,
                zone=(0, 127),
                vel_sw=multi.VelocitySwitching(
                    sw_type=0,
                    amount=0
                ),
                receive_channel=3
            ),
            multi.Section(
                instrument=100,
                volume=100,
                pan=0,
                effect_path=1,
                transpose=0,
                tune=0,
                zone=(0, 127),
                vel_sw=multi.VelocitySwitching(
                    sw_type=0,
                    amount=0
                ),
                receive_channel=4
            )
        ]
    )
    #print(multi_patch)

    message += bytes(multi_patch)
    message += bytes([SYSEX_END])

    if args.outfile is not None:
        out_filename = args.outfile
    print(f'Writing {len(message)} bytes to "{out_filename}"')
    helpers.write_file_data(out_filename, bytes(message))
