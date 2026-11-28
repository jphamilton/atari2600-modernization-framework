# Playfield score digits

## Overview

A score is often four low-resolution digits painted with the playfield, not with a player sprite. Score mode gives the left half of the screen one color and the right half another. The bit order of the three playfield registers is not the same, so a glyph row that must look alike in every digit slot is stored twice in one byte: the on-screen pattern, and that pattern reversed.

A behavioral port can draw the decoded pattern. The reversed copy is there so the 6502 can hand the same byte to more than one register.

## Hardware behavior

`CTRLPF` bit 1 selects score mode when bit 2 is clear. The left half of the playfield is then colored by `COLUP0` and the right half by `COLUP1`. The ball stays on `COLUPF`. Bit 0 clear means the right half repeats the same 20 dots in the same order. It does not mirror them. A program that wants different digits on the right writes the registers again after the beam has passed the left copy.

The hardware reference gives the dot order. With reflection clear:

```text
PF0 bits 4,5,6,7    PF1 bits 7,6,5,4,3,2,1,0    PF2 bits 0,1,2,3,4,5,6,7
```

Each dot is four color clocks. `PF0` shows only its upper nibble, and it shows that nibble reversed: bit 4 is the leftmost dot. `PF1` shows bit 7 on the left. `PF2` shows bit 0 on the left.

A write replaces the register from that color clock onward. Dots the beam has already passed keep the previous value. Writes during horizontal blank cover the whole coming line.

## The mirrored nibble

One row of a digit is four dots. Call that pattern `abcd`, with `a` on the left.

- Sent through `PF0`, the on-screen dots are bits 4,5,6,7. The upper nibble has to be `dcba` so that reversal puts `a` on the left.
- Shifted right by four and sent through `PF2`, bits 0,1,2,3 are the old bits 4,5,6,7. The same upper nibble `dcba` again shows `a` on the left. The upper four bits of the shifted byte are zero, so `PF2` also emits four blank dots after the digit.
- Placed in a nibble of `PF1`, bit 7 of that nibble is the leftmost dot. The lower nibble of the glyph byte is stored as `abcd` and copied into `PF1` without reversing it.

The byte is therefore `dcba abcd`. The lower nibble is the picture. The upper nibble is the lower nibble reversed. A symmetric row such as `0110` has identical nibbles. An asymmetric row does not, and drawing the raw byte left to right swaps one of the two copies.

Which nibble a kernel actually sends depends on the register it writes. Outer digits in the usual arrangement travel through `PF0` and `PF2` and therefore use the reversed upper nibble. Inner digits travel through `PF1` and use the lower nibble. Both come from the same table, which is why both copies exist.

## Porting considerations

Decode each row from the lower nibble, most significant bit on the left. Draw that pattern at the color-clock span the kernel's stores actually cover, in the score-mode color of that half of the screen.

Keep a mid-line rewrite if the left and right scores differ. Keep a second scanline if the kernel shows some digits on one line and the others on the next. Those choices are the game's kernel. This document only fixes the byte.

Playfield dots are four color clocks wide. That widening is the register, not a scale value in `NUSIZ`.

## Known pitfalls

- Treating bit 7 of a glyph byte as the leftmost playfield dot. On `PF0` and on a shifted `PF2` the upper nibble is stored reversed.
- Assuming the right half of the screen is a mirror of the left because the byte itself contains a mirror. Reflection is `CTRLPF` bit 0. With that bit clear, the right half shows whatever was written for it.
- Leaving `PF0` or `PF2` set after the score. Only the registers the epilogue stores are cleared.

## Verification

For a row whose lower nibble is `abcd`, the upper nibble is `dcba`. Showing the upper nibble through `PF0` (bits 4 then 5 then 6 then 7) and the lower nibble through `PF1` (bit 3 of that nibble on the left, down to bit 0) produces the same four dots.

## References

- `.cursor/docs/ATARI_2600_SPECIFICATIONS.md` — `CTRLPF`, `PF0`, `PF1`, `PF2`, score-mode priority
- `player-reflection.md` — player reflection is `REFP0` and `REFP1` bit 3, a different register
