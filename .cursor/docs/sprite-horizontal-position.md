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

## A split before the loop

Some programs shorten the loop by peeling off three trips when the coordinate is large. The sequence, verified as an instruction pattern, is:

```text
coarse = 0
A = A + 1
if A >= 45:
  A = A - 45
  coarse = 3
carry = 1
repeat:
  coarse = coarse + 1
  A = A - 15
while the subtract did not borrow
A = (NOT A) - 6 - 1
A = A << 4
```

`45` is three times `15`, so the preload of 3 matches the trips that were skipped. The add of 1 happens before that test. The failing subtract leaves carry clear, so the following subtract-with-borrow of 6 also subtracts the borrow: complement, then minus 7. The four shifts park that byte in the motion nibble.

This is a different remainder from `A xor 7`. A coordinate run through one encoding does not produce the other encoding's nibble. The strobe is still the coarse place, and `HMOVE` still applies the nibble later. A port that keeps the color-clock coordinate does not store either nibble.

## Porting considerations

Keep the coordinate the game computed. Apply it to the object before the picture that should show it. Do not apply `HMOVE`'s eight-pixel left border unless a visible edge of the picture depends on it. A picture-start strobe on the line before blank clears often does: the next line is the first visible line, and clocks 0–7 there are black even when playfield or background would have drawn something else (`frame-structure.md`). Do not keep the motion nibble as a second coordinate. After the strobe it is an implementation remainder.

If two objects are positioned a fixed delta apart, that delta is in color clocks at this layer. Confirm it in the game's own constants before converting to a port pixel.

## Known pitfalls

- Treating `RESPx` as a store of the coordinate. The written byte is discarded.
- Strobing `HMOVE` on the same line as the motion-register write, or late in the line, and taking the extra offsets documented with `HMOVE`.
- Letting the divide loop cross a page.
- Forgetting that a mid-picture call consumes a scanline and so changes how many lines remain in the kernel.
- Treating a `CMP $80` in front of `SEC` as a test of the variable at the first RAM byte. The compare is a three-cycle pad. `SEC` replaces the flags, the byte is unchanged, and the strobe is nine color clocks later than the same loop without the pad. The remainder encoding is unchanged. See `riot-ram.md`.
- Reusing a coarse count in a different wait and expecting the divide routine's column. The column is the cycle of the wait that actually strobes, plus the later `HMOVE`. One extra CPU cycle in that wait moves the object three color clocks. A count that has been shortened, or a negative count that waits by incrementing, is a different strobe from the divide loop that produced the count.

## Verification

For a coordinate that is a multiple of 15, the motion nibble should be the fine adjustment that lands the object on that multiple after one in-blank `HMOVE`, and a one-count change in the coordinate should move the object by one color clock and not by fifteen. A branch that crosses a page should miss by three color clocks relative to the same routine assembled so the branch stays in page.

## Open questions

The hardware reference describes `RESPx` and `HMOVE` but does not specify either remainder encoding. The `xor 7` sequence and the split-at-45 sequence are programming patterns associated with those registers. A program with another shift sequence has another remainder and needs its own check.

## References

- `.cursor/docs/ATARI_2600_SPECIFICATIONS.md` — horizontal timing, `RESPx`, `HMxx`, `HMOVE`, `HMCLR`
- `frame-structure.md` — when `HMOVE` runs relative to the picture
- `riot-ram.md` — a zero-page compare used as a timing pad
