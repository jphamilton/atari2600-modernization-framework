# Atari 2600 platform knowledge

Reusable facts for any 2600 port. Game-specific behavior belongs in `analysis/`. The hardware reference is [ATARI_2600_SPECIFICATIONS.md](ATARI_2600_SPECIFICATIONS.md) and is not edited by analysis.

| Document | What it covers |
| --- | --- |
| [frame-structure.md](frame-structure.md) | Software-timed sync, borders, picture, `HMOVE`, collision-latch lifetime, a multiplexed latch sample, and when a border timer releases the picture. |
| [fractional-motion.md](fractional-motion.md) | An 8-bit carry accumulator as a motion clock, including a second addend for the other television frame rate. |
| [decimal-mode.md](decimal-mode.md) | `SED` and `CLD` for a multi-byte BCD score, and the compares and shifts that stay binary. |
| [border-deadline.md](border-deadline.md) | How to count a border's timer arrival from a DASM listing, including the `WSYNC` stall. |
| [riot-ram.md](riot-ram.md) | The 128-byte RIOT variable store, the call stack that shares it, zero-page reads used only as timing, a pointer high byte a low-byte store leaves in place, and the indexed page clear. |
| [riot-ram-stack-clear.md](riot-ram-stack-clear.md) | Zeroing RIOT RAM by pushing through the `$0180`–`$01FF` mirror, and the TIA writes that loop also performs. |
| [console-input.md](console-input.md) | Active-low joystick bits, the `INPT4`/`INPT5` latch in `VBLANK`, console switches versus the CPU reset vector, and a color-bit read that only recolors. |
| [sprite-horizontal-position.md](sprite-horizontal-position.md) | Coarse placement with a divide-by-15 wait and a fine `HMOVE` remainder, including a split at 45. |
| [two-line-kernel.md](two-line-kernel.md) | One stored sprite row for two television lines, and the vertical-delay bit that picks the line. |
| [missile-enable-bit.md](missile-enable-bit.md) | A missile dot as bit 1 of a fetched byte, and the width in `NUSIZ` bits 4–5. |
| [tia-audio.md](tia-audio.md) | The two audio channels: tone, divider, and volume hold until the next store. |
| [playfield-digits.md](playfield-digits.md) | Score-mode playfield digits, and why each glyph row is stored as two mirrored nibbles. |
| [player-reflection.md](player-reflection.md) | `REFP0` and `REFP1` bit 3, why a second stored graphic or a comment that says mirror is not player reflection, and why a bit-column sentence has to match every listed byte. |
