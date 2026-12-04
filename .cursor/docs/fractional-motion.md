# Fractional motion

## Overview

An 8-bit accumulator and a constant addend move an object on the frames the add carries. The carry rate is the speed. A second television standard keeps the same real-time speed by storing a different addend, not by skipping frames in the port.

## Behavioral semantics

Each frame adds an unsigned byte to an unsigned accumulator. The object steps once when that add sets carry. The stored byte is the low 8 bits of the sum. Carry clear means no step.

Over a long run the step rate is `addend / 256` steps per frame, plus one extra step per 256 frames for each carry that was already set when the add began. `CLC` before the add makes the rate exactly `addend / 256`. An add that follows a shift uses that shift's carry.

A comment that says "N out of M frames" matches this only when `addend / 256 = N / M` and the add starts with carry clear. The other television build often keeps the comment and changes the byte. The byte is the rate.

Resetting the accumulator to 0 drops any pending fraction. The next step waits until the adds from 0 carry. That is later than the long-run rate suggests.

The accumulator is ordinary RAM. A room change that does not store it keeps the phase. Frames that skip the add freeze the phase.

A skipped add is a branch or jump that does not execute the add. The byte stays as it was, unless another instruction on that same path stored it. Storing 0 and then executing the add is a reset, not a skip. The pending fraction is gone, and the add leaves the addend, because a one-byte addend added to 0 does not carry. A frame that does not step can be either path. Decide by whether the add instruction executes. The missing step is not the evidence.

## NTSC and PAL

NTSC play is about 60 frames per second and PAL about 50. The ratio is `60/50 = 6/5`. A PAL addend near `NTSC addend * 6/5` produces about the same steps per second. Rounding changes the rate. Do not replace the PAL byte with the NTSC "N out of M" fraction.

## Porting considerations

Step when the 8-bit sum wraps. Do not step on a fixed subset of frame numbers unless that subset is what the accumulator produces from the same seed and the same skipped frames.

Keep a separate accumulator per moving group when the program does. Sharing one accumulator, or clearing it on a room change the program does not clear, changes who steps on the next frame.

A port that runs only one television build uses that build's addend every frame. It does not also apply the other build's addend.

## Known pitfalls

- Treating a copied "N out of M" comment as the other build's byte.
- Ignoring a carry that a preceding shift left set.
- Converting the rate to steps per second and then stepping on a clock. The original steps on frames, and skipped frames do not add.
- Treating a store of 0, or a frame that does not step, as a skipped add. Find the add. A store that falls through into it still adds, and the byte becomes the low 8 bits of the sum. A path that does not reach the add leaves the previous byte, unless a different store on that path wrote it.

## References

- 6502 `ADC` and the carry flag. The television timing that makes two addends necessary is in `.cursor/docs/ATARI_2600_SPECIFICATIONS.md` under video dimensions.
