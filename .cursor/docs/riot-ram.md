# RIOT RAM as the variable store

## Overview

The 6507's only general-purpose RAM is the 128 bytes of RIOT RAM at `$0080`–`$00FF`. Game variables live there. The call stack lives there too, because the stack page is the mirror at `$0180`–`$01FF`. A behavioral port keeps a variable record and a call stack as separate storage. It does not reserve a 128-byte mirror.

Two different loops zero this RAM. Pushing through the stack mirror is `riot-ram-stack-clear.md`. An indexed store down the zero page is below.

## Hardware behavior

RIOT RAM is selected by A12 = 0, A9 = 0, A7 = 1. The hardware reference lists the window as `$0080`–`$00FF` and the mirrors, including `$0180`–`$01FF`. `$0000`–`$007F` is TIA, not RAM. A zero-page operand below `$80` is a TIA access.

The stack pointer addresses `$0100` plus S. `$0100`–`$017F` is a TIA mirror. `$0180`–`$01FF` is the same 128 RAM bytes as `$0080`–`$00FF`. S = `$FF` means the next push writes `$01FF`, which is the RAM cell `$00FF`. Pushes grow downward through the variable store.

Zero-page indexed addresses wrap inside `$0000`–`$00FF`. The hardware reference states that `nn+X` and `nn+Y` stay in page zero: `$C0+$60` is `$0020`, not `$0120`.

`(zp,X)` and `(zp),Y` read a 16-bit pointer from page zero. On this console the only RAM in that page is `$0080`–`$00FF`, so a pointer those modes will follow has to sit in the variable store. `JMP (absolute)` does not have that restriction. Its operand can be a RAM pointer or a ROM address.

## Stack and the unused gap

Programs pack named variables upward from `$80` and leave a gap under `$FF`. Return addresses and `PHA` bytes occupy the top of the gap. Two bytes are pushed per `JSR`. One byte is pushed per `PHA`. The pointer is the first free byte, so a push writes the current top and then decrements S.

After a matching `RTS` or `PLA`, S is back where it started. The bytes the stack wrote stay in RAM until a later push covers them. They are not a second copy of the named variables. A cell in the gap is safe only while the deepest live stack use stays above it.

`SEI` masks IRQ. It does not mask NMI. The 6507 has no NMI pin, so the NMI vector is unused on this console. A `BRK` would still push three bytes and take the IRQ vector. A program that never executes `BRK` and never enables IRQ does not take that path.

## Indexed page clear

A second cold-start idiom stores one byte down the zero page:

```text
A = 0
X = start
repeat:
  store A at (base + X)   ; base is a zero-page address, often VSYNC ($00)
  X = X + 1
until X has wrapped to 0
```

The store is absolute,X, not a zero-page indexed mode. Absolute,X does not wrap inside page zero. Zero-page indexed `nn+X` does wrap; that rule is the hardware reference, and it is not this loop. With the base at `$00` and X running from the start value through `$FF`, every sum is still in `$0000`–`$00FF`. A base of `$80` and an X of `$80` would write `$0100`, a TIA mirror, not RAM. This loop does not do that: X stops when it wraps to 0, and the base plus that X stays in page zero.

When `base` is `$00` and `start` is 0, the loop writes `$0000`–`$00FF`. `$0000`–`$007F` are TIA registers. `$0080`–`$00FF` are the 128 RAM bytes. The stack pointer is not modified. RIOT I/O at `$0280` is not written.

When `start` is above `$80`, the bytes below `start` stay as they were, and the TIA registers are not in the written range. A round restart can reuse this loop to clear a suffix and keep a prefix. The prefix is whatever the previous round left there, not a fresh zero.

The TIA stores are a side effect of walking the page. They are not video setup. Startup that cares about a register stores it again afterward. The audio registers sit in `$0015`–`$001A`. A full-page clear writes zero there. Volume 0 is off in the hardware reference under Audio. A program that does not store those registers again leaves both channels at that zero.

## Timing operands

A zero-page read or read-modify-write is sometimes only a cycle burn aimed at whatever variable occupies that address.

`CMP $80` is a three-cycle zero-page compare. It reads the first RAM byte and sets the flags. A following `SEC`, or any other flag write, discards those flags. The byte is unchanged. The compare is not a test of the variable stored at `$80`.

`ROL` of a zero-page byte and `ROR` of the same byte, back to back, take five cycles each. Both rotate through carry. The pair restores the original byte and the original carry:

- `ROL` shifts the byte left, inserts the old carry at bit 0, and saves bit 7 in carry.
- `ROR` shifts that result right, inserts that saved bit 7 at bit 7, and the bit that falls out is the carry `ROL` had inserted, which is the original carry.

The byte and the carry match their values from before the pair. A port must not count the pair as an update of the variable at that address. An interrupt between the two rotates would leave the byte shifted. With IRQ masked and no NMI, the pair is atomic in practice.

`LDA` of a zero-page address is three cycles. When the next instruction replaces the accumulator, the load does not update the variable. It is a read of whatever byte occupies that address. A port must not count it as a use of that variable.

## Porting considerations

Keep one record for the bytes the program names. Zero it at cold start in one step. Do not allocate the unnamed gap unless the program reads it.

A restart that begins the indexed clear above `$80` must leave that prefix unchanged. Preserve a byte the round-restart path does not store. A restart that writes only some of the record leaves the rest at whatever the previous round stored.

Indirect graphics and collision pointers are ordinary addresses in the port. The 6502 needed them in this RAM because `(zp),Y` cannot point at a pointer in a register.

## Known pitfalls

- Treating `$0100`–`$017F` as RAM. It is a TIA mirror.
- Letting the stack grow into a named variable. The picture then shows stack bytes as game state.
- Treating a timing `CMP`, `LDA`, `ROL`, or `ROR` at a variable's address as a use of that variable.
- Assuming a pointer's high byte changes because the low byte was stored. The high byte stays at the last value written to it.
- Treating the TIA stores in an indexed page clear as the program's picture setup.
- Zeroing the whole record on a restart whose loop starts above `$80`.
- Placing a `(zp),Y` pointer outside page zero. The mode cannot see it.
- Assuming a push decrements S before the write. The write uses the old pointer, so the first push from S = `$FF` lands on `$00FF`.

## Verification

After a balanced call, S is the value the program left there, and every named address outside the pushed range still holds the last store the program made. A `ROL`/`ROR` pair on a scratch cell leaves that cell and carry unchanged. A `CMP $80` followed by `SEC` leaves the cell unchanged and carry set. An `LDA` of a zero-page cell followed by another `LDA` leaves the cell unchanged. An indexed clear from `$00` leaves `$0080`–`$00FF` zero and does not change S. The same loop started at `$85` leaves `$0080`–`$0084` untouched. A store to a pointer's low byte leaves its high byte unchanged.

## References

- `.cursor/docs/ATARI_2600_SPECIFICATIONS.md` — PIA RAM, PIA RAM mirrors, stack pointer, zero-page and indirect addressing
- `riot-ram-stack-clear.md` — the other wipe: zeroing the mirror by pushing, and the TIA writes that loop also performs
