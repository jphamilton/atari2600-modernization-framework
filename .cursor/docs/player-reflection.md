# Player reflection

## Overview

A player graphic is eight dots in `GRP0` or `GRP1`. With reflection clear, bit 7 is the leftmost dot. Reflection is bit 3 of `REFP0` or `REFP1`. A comment, a branch name, or a second table of bytes is not that register.

The same mistake can occur in any port. A listing that says mirror, inverse, or orientation, or that keeps two pictures and flips a RAM bit between them, still has to be checked against the stores and against the bytes.

## Hardware behavior

`REFP0` is `$0B` and `REFP1` is `$0C`. Bit 3 set draws that player's graphic least-significant bit first. Bit 3 clear draws bit 7 on the left. The other bits are unused. Both registers are write-only.

A program that never stores them keeps whatever the last write left, including a zero that arrived through the TIA mirror at cold start (`riot-ram-stack-clear.md`). A later store is the only thing that changes the bit.

## What the bytes are

Copying a different ROM byte into `GRP0` or `GRP1` shows that byte. It does not set `REFP0` or `REFP1`.

A row is a bit-reverse of its partner only when reversing the eight bits of one byte equals the other byte. One matching row does not make the table a reflection. A whole sprite is a bit-reverse only when every row matches. A symmetric row matches its own reverse and is not evidence that the register is set.

A sentence that one bit is set on a stated set of rows is true only when every one of those bytes has that bit set. One listed byte that clears the bit makes the sentence false. The usual miss is the last row: the body of the graphic is solid, and the bottom byte is not. The bytes are the shape. A summary that disagrees with a listed byte is discarded, and the bytes stay. Recompute the column from the bytes before publishing the sentence. Count bit 7 as the leftmost dot only while that player's reflection bit is clear.

## Porting considerations

Draw bit 7 on the left while that player's reflection bit is clear. Flip the graphic horizontally only when bit 3 of its `REFP` register is set.

Keep a second stored picture as its own bytes. Derive it by reversing the first picture only on the rows where the bytes are a bit-reverse.

## Known pitfalls

- Reading a comment or a label as a store to `REFP0` or `REFP1`. The words mirror, inverse, and orientation name an intention. The picture is the stores and the bytes.
- Calling a second sprite table a mirror because one row, or one sprite in a set, is a bit-reverse. Compare every row. Call a row a bit-reverse only where the reversed bits match.
- Marking rows in prose when the published pictures have no such marks. The bytes are the comparison.
- Writing that a bit is set on every listed row because it is set through the body of the graphic. Check that bit in every byte, including the last. The listed bytes win.
- Assuming reflection stays at power-on without searching for a store, and assuming a second table implies the register was written.

## Verification

Search the image for stores to `REFP0` and `REFP1` before describing a player as reflected. For each pair of bytes, reverse one and compare. The row matches only when the results are equal. The sprite is a reflected copy only when every row matches and the description is of the bytes. Horizontal reflection of the object on screen is the register.

For a claim that bit N is set on a stated set of rows, mask each of those bytes with that bit. The claim holds only on the rows where the mask is nonzero.

## References

- `.cursor/docs/ATARI_2600_SPECIFICATIONS.md` — `GRP0`, `GRP1`, `REFP0`, `REFP1`
- `riot-ram-stack-clear.md` — a cold-start wipe can write the TIA mirror, including these registers
- `playfield-digits.md` — playfield reflection is `CTRLPF` bit 0, a different register
