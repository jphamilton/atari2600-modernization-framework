# Two-line kernel

## Overview

A picture often updates a player once for every two television lines. The object is twice as tall as the number of stored rows, and one bit of its vertical position chooses which of the two lines adopts the new graphic.

A behavioral port can draw each stored row as two lines. The bit still matters: it moves the row by one television line.

## Hardware behavior

`VDELP0` and `VDELP1` bit 0 are the delay enables. With the bit clear, a write to `GRP0` or `GRP1` becomes the displayed graphic immediately. With the bit set, the write sits in the delay latch until the other player graphic is written. The hardware reference under vertical delay calls that latch copy the reason the delay can act inside one line.

Bit 0 is the only bit that enables the delay. A store of a full coordinate still enables the delay exactly when that coordinate is odd.

## The pair

One kernel step is two scanlines. The program writes the latched graphic on one line of the pair and fetches the next row during the same step. The fetched row is what the next step displays. The step that decides a row is not the step that shows it.

An odd coordinate sets the delay bit, so the graphic written at the start of the pair appears when the other player is written later in that pair. An even coordinate shows it at the first write. The two choices are one television line apart. The stored rows do not change.

Missiles and the playfield may be written on only one line of the pair. That line is the one whose enable or playfield value is visible for the whole pair, until the next write.

## Porting considerations

Draw each stored row on two successive lines. Shift that pair by one line when the object's delay bit is set. Keep a one-step latch if a later row is fetched during the step that shows the previous row: the first displayed row is the row fetched on the previous step, and a clear written on the match step is the row shown on the next step.

The delay bit is not a second sprite and not player reflection (`player-reflection.md`).

## Known pitfalls

- Treating a two-line kernel as one row per scanline. The bitmap is then half as tall and twice as fast.
- Ignoring bit 0 of the vertical, so odd and even positions share a line.
- Showing a row on the step that fetches it. The latch displays that row on the following step.

## References

- `.cursor/docs/ATARI_2600_SPECIFICATIONS.md` — `VDELP0`, `VDELP1`, `GRP0`, `GRP1`
- `player-reflection.md` — reflection is `REFP` bit 3
