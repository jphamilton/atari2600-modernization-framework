# Missile enable bit

## Overview

A missile has no bitmap register. `ENAM0` and `ENAM1` bit 1 turns the single dot on. A kernel that stores a memory byte into that register is using bit 1 of the byte as the dot. The other seven bits do not show.

Width is separate. It is bits 4–5 of `NUSIZ0` or `NUSIZ1`, the same register that also holds the player copy count in bits 0–2.

## Hardware behavior

The hardware reference defines bit 1 as the enable and bits 4–5 as a width of 1, 2, 4, or 8 color clocks. A store replaces the enable from that color clock on. The next store is the next change. A byte of `$00` turns the dot off. Any byte with bit 1 set turns it on, including a byte that was stored for some other purpose.

`RESMPx` bit 1 hides the missile and locks it to the player. A program that never stores those registers does not use that lock.

## A slid pointer

One arrangement keeps a fixed run of bytes whose bit 1 is set, and points the kernel at `base - vertical`. The kernel then reads `(pointer),Y` with Y the scanline index. When Y equals the vertical, the read is `base`. A run of three bit-1 bytes at `base` is three kernel steps tall, aligned to that vertical. Adding a constant to the pointer before the kernel selects a different run, often a single enabled byte, without a second bitmap.

The high byte of the pointer has to stay in the page that holds the run. A subtract or an add that wraps the low byte and does not fix the high byte still reads that page.

## Porting considerations

Draw a one-dot missile on each step whose fetched byte has bit 1 set. Use the width in bits 4–5 for that picture. Do not draw the other bits of the fetched byte, and do not treat the player-copy field as the missile's shape. A later store of the whole `NUSIZ` byte can clear the width and the copy count together.

## Known pitfalls

- Drawing every bit of the fetched byte as an eight-dot sprite. Only bit 1 enables the missile.
- Keeping a wide missile after a store that wrote a zero copy count and a zero width.
- Assuming a `$FF` in a data table is an eight-dot glyph. In this use it is one enabled step.

## References

- `.cursor/docs/ATARI_2600_SPECIFICATIONS.md` — `ENAM0`, `ENAM1`, `NUSIZ0`, `NUSIZ1`, `RESMP0`, `RESMP1`
