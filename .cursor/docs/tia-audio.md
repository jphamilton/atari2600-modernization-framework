# TIA audio channels

## Overview

The television interface has two audio channels. Each channel holds a tone, a divider, and a volume until the next store. A port reproduces that sequence. It does not need a recording of the television signal.

## Registers

The hardware reference under Audio is the map.

| Register | What the low bits hold |
| --- | --- |
| `AUDC0`, `AUDC1` | Four bits. The tone or noise pattern. |
| `AUDF0`, `AUDF1` | Five bits. The frequency divider, 1 through 32. |
| `AUDV0`, `AUDV1` | Four bits. Volume 0 through 15. |

A store of a wider byte still presents only those bits. The reference lists the sixteen `AUDC` patterns, from a flat output through polynomial noise to pure tones divided by 2, 6, 31, or 93. Volume 0 is the reference's recommended mute. It also leaves open whether volume 0 is silent on every television standard without `AUDC` 0. A program that mutes by storing volume 0 is using that recommendation. Do not invent a second mute the program does not store.

The two channels are mixed to one television signal. They do not pan.

## Behavioral semantics

A store replaces that register immediately and the value holds across frames until another store. Silence at the start of a frame is a volume store of 0, or a volume left at 0. A later store in the same frame brings the channel back.

`AUDC` selects the pattern. `AUDF` selects how fast that pattern clocks. Changing only the divider changes pitch and leaves the pattern in place. Changing only `AUDC` changes the pattern and leaves the divider in place.

There is no duration register. The number of frames a tone lasts is the number of frames until the next store.

## Porting considerations

Keep the last triple for each channel and change a register only when the program stores it. Schedule those stores on the same frames as the program. A table of frequency bytes is the program's data. The divider is the low five bits of the stored byte.

Polynomial patterns are the reference's shift-register shapes. A port can play the named pattern or a faithful substitute. It should not replace a pure tone with noise, or the reverse, when `AUDC` selected one of them.

## Known pitfalls

- Treating `AUDF` as a pitch in hertz without the `AUDC` divider. The same divider byte is a different pitch under a different control.
- Clearing a channel by writing `AUDC` when the program only wrote volume 0.
- Holding a note for a fixed length that the stores do not have.

## References

- `.cursor/docs/ATARI_2600_SPECIFICATIONS.md` — `AUDC0`, `AUDC1`, `AUDF0`, `AUDF1`, `AUDV0`, `AUDV1`, and the pattern list
