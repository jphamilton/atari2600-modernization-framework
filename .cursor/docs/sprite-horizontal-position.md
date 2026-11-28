# Coarse horizontal sprite position

## Overview

Player, missile, and ball horizontal positions are not an X coordinate register. The program waits until the beam is at the desired color clock and strobes a reset register. A small signed offset in the matching motion register, applied by `HMOVE` on a following line, fills in the gap the wait loop cannot hit.

A behavioral port can store a pixel coordinate and skip this. The routine is worth documenting because it burns a whole scanline, it is why objects are often positioned in the border or in a gap in the picture, and the value in the motion register is not the coordinate.

## Hardware behavior

A scanline is 228 color clocks: 68 of horizontal blank and 160 of picture. One CPU cycle is three color clocks.

Strobing `RESP0`, `RESP1`, `RESM0`, `RESM1`, or `RESBL` resets that object's counter to the current beam position. The write is what matters. The data is ignored.

`HMP0`, `HMP1`, `HMM0`, `HMM1`, and `HMBL` hold a motion offset in the high nibble. `HMOVE`, strobed during horizontal blank, adds that offset to the object's position. The hardware reference states the result wraps modulo 160. `HMOVE` during horizontal blank also blacks the left eight pixels of the next scanline. Do not change a motion register for at least 24 CPU cycles after `HMOVE`.

`HMCLR` zeroes all five motion registers.

## The divide-by-15 loop

The usual routine targets a color-clock coordinate in A and an object index in X (0 player 0, 1 player 1, 2 missile 0, 3 missile 1, 4 ball).

```text
WSYNC
carry = 1
while A can subtract 15:
  A = A - 15
A = A xor 7
A = A << 4
strobe the reset register for object X
store A in the motion register for object X
```

Each taken loop is five CPU cycles, which is 15 color clocks, so the strobe lands on a 15-color-clock grid. The last, failing, iteration is four cycles. The exclusive-or and the four shifts turn the remainder into the motion nibble that `HMOVE` will apply on a later line. The reset alone is the coarse place. Until `HMOVE`, the object is at the coarse place, not at the requested coordinate.

The loop must not cross a 256-byte page. A page-crossing branch takes an extra CPU cycle and shifts the strobe by three color clocks.

This routine always spends the `WSYNC`, so calling it in the picture costs the current scanline and positions the object on the next one. Calling it in the upper border arms the motion register for the `HMOVE` that starts the picture.

## Porting considerations

Keep the coordinate the game computed. Apply it to the object before the picture that should show it. Do not apply `HMOVE`'s eight-pixel left border unless a visible edge of the picture depends on it. Do not keep the motion nibble as a second coordinate. After the strobe it is an implementation remainder.

If two objects are positioned a fixed delta apart, that delta is in color clocks at this layer. Confirm it in the game's own constants before converting to a port pixel.

## Known pitfalls

- Treating `RESPx` as a store of the coordinate. The written byte is discarded.
- Strobing `HMOVE` on the same line as the motion-register write, or late in the line, and taking the extra offsets documented with `HMOVE`.
- Letting the divide loop cross a page.
- Forgetting that a mid-picture call consumes a scanline and so changes how many lines remain in the kernel.
- Treating a `CMP $80` in front of `SEC` as a test of the variable at the first RAM byte. The compare is a three-cycle pad. `SEC` replaces the flags, the byte is unchanged, and the strobe is nine color clocks later than the same loop without the pad. The remainder encoding is unchanged. See `riot-ram.md`.

## Verification

For a coordinate that is a multiple of 15, the motion nibble should be the fine adjustment that lands the object on that multiple after one in-blank `HMOVE`, and a one-count change in the coordinate should move the object by one color clock and not by fifteen. A branch that crosses a page should miss by three color clocks relative to the same routine assembled so the branch stays in page.

## Open questions

The hardware reference describes `RESPx` and `HMOVE` but does not specify this remainder encoding. The encoding above is the common programming pattern associated with those registers. A program with a different shift sequence has a different remainder and needs its own check.

## References

- `.cursor/docs/ATARI_2600_SPECIFICATIONS.md` — horizontal timing, `RESPx`, `HMxx`, `HMOVE`, `HMCLR`
- `frame-structure.md` — when `HMOVE` runs relative to the picture
- `riot-ram.md` — a zero-page compare used as a timing pad
