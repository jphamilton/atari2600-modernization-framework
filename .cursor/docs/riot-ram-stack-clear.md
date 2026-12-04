# Clearing RIOT RAM through the stack

## Overview

The 6507 has a 13-bit address bus. The 128 bytes of RIOT RAM at `$0080`–`$00FF` are mirrored at `$0180`–`$01FF`. That second window is also the top half of the 6502 stack page. A cold-start routine can zero RAM by pushing zeros onto the stack. No store to `$0080` is required.

A behavioral port does not have this mirror. It zeros its variables directly. The pattern matters when reading startup code, so a zero that arrived through the stack is not mistaken for a leftover, and so TIA writes performed by the same loop are not mistaken for initialization.

## Hardware behavior

RIOT RAM is selected by A12 = 0, A9 = 0, A7 = 1. Those addresses include `$0080`–`$00FF` and the mirror `$0180`–`$01FF`. `$0100`–`$017F` is not RAM. A7 is clear there, so that range is a TIA mirror.

`PHA` writes A to `$0100` plus the current stack pointer, then decrements the stack pointer. The write uses the old pointer.

Reset and interrupt vectors are three addresses at the top of the cartridge, not console switches. See `console-input.md` for the reset switch.

## The push loop

A loop seen at cold start:

```text
X = 0
A = 0
S = 0
repeat:
  X = X - 1
  push A
until X is 0
push A once more
```

Verified from the `PHA` order and the mirror map.

| Push | Stack pointer before the push | Address written | What that is |
| --- | --- | --- | --- |
| 1 | `$00` | `$0100` | TIA mirror |
| 2 through 129 | `$FF` down to `$80` | `$01FF` down to `$0180` | All 128 RAM bytes |
| 130 through 256 | `$7F` down to `$01` | `$017F` down to `$0101` | TIA mirror |
| Extra push | `$00` | `$0100` | TIA mirror again |

After the extra push the stack pointer is `$FF`. RAM `$0080`–`$00FF` is zero, including the byte at `$00FF`, which is the same cell as `$01FF`.

The TIA-mirror writes store zero into whatever write-only register the low address aliases. They are a side effect of walking the stack page. Startup code that cares about a TIA register stores it again afterward. Do not read those incidental stores as the program's video setup.

The audio registers are in that mirror. `$0115`–`$011A` alias `AUDC0`, `AUDC1`, `AUDF0`, `AUDF1`, `AUDV0`, and `AUDV1`. The loop writes zero to all six. Volume 0 is off in the hardware reference under Audio. A program that does not store those registers again leaves both channels at that zero.

The loop does not write RIOT I/O. Timer and port registers are outside `$0100`–`$01FF`.

## Porting considerations

Zero the variable store in one step at cold start. Do not model the stack mirror unless the port is a hardware model.

Distinguish this memory wipe from the console reset switch. The switch is a bit the frame may sample. Pressing it does not, by itself, run this loop. Only the CPU reset path, or an interrupt vectored at the same entry, does.

A port that keeps a software stack has no reason to leave the stack pointer at `$FF` for gameplay fidelity. Nothing observable in the picture depends on it once RAM is zero and the program has finished reading any I/O it samples at startup.

## Known pitfalls

- Assuming `PHA` decrements first. The write would then miss `$01FF` or hit a different TIA address, and a transcription of this loop would "clear" the wrong cells.
- Treating `$0100`–`$017F` as RAM. It is not on this console.
- Assuming the RIOT timer was cleared because RAM was cleared. `INTIM` is a different address. A read of it immediately after this loop is a read of whatever the timer already held.
- Treating that read as a free seed choice, or replacing a nonzero read with a constant, when the program stores the byte. The hardware reference does not define the value. The program's own branch is the rule: the stored byte is the read, except where the program substitutes a constant for zero. The `11111111` in the I/O map's used-bits column is not a power-on value.

## Verification

After the loop, every address `$0080`–`$00FF` reads zero and the stack pointer is `$FF`. `$0180` reads back the same byte as `$0080`. A breakpoint on stores below `$0080` during the loop should see zeros and no RAM targets.

## Open questions

The hardware reference does not define the power-on contents of RAM or of `INTIM` before this loop runs. After the loop, RAM contents are defined by the loop. `INTIM` is not.

## References

- `.cursor/docs/ATARI_2600_SPECIFICATIONS.md` — Memory and I/O Map, PIA RAM mirrors, cartridge vectors
- `riot-ram.md` — the same 128 bytes as the variable store and the call stack, and the indexed page clear that zeros them without pushing
- `console-input.md` — console reset switch versus the CPU reset vector
