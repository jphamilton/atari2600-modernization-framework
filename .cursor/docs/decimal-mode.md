# Decimal mode

## Overview

`SED` makes `ADC` and `SBC` add and subtract binary-coded decimal. `CLD` returns those two operations to binary. A score stored as BCD bytes has to use that addition, or the carry into the next digit will not match.

## Behavioral semantics

Each byte holds two digits. The low nibble is the ones digit of that byte and the high nibble is the tens digit. A legal digit is 0 through 9.

`ADC` in decimal mode adds the bytes and the incoming carry one digit at a time and writes a decimal carry out. `SBC` borrows the same way. `CMP`, `AND`, `ORA`, `EOR`, shifts, and increments stay binary while decimal mode is on. A compare that was meant to look at a decimal threshold is still an unsigned binary compare.

A multi-byte score adds the points to the least-significant byte, then adds 0 to each more-significant byte so only the carry moves. The points themselves are a BCD byte. Adding the binary value 50 and adding the BCD byte `$50` are different operations. `$50` is five tens.

Shifts and masks are binary. A count shifted left four bits is `count * 16` as an integer. For a count of 0 through 9 that integer is also the BCD encoding of `count * 10` (`$00`, `$10`, … `$90`). Past 9 it is not a pair of decimal digits. An add of that byte is decimal only when `SED` is still set.

## Porting considerations

Store each score byte as two digits, or keep one integer and apply the same digit carry the decimal add would have produced. A binary integer that is only converted for display crosses a thousand at a different total than BCD `$50` added into `$50`.

Clear decimal mode before a binary compare, or do the compare in the port without a decimal flag. Leaving decimal mode on does not change `CMP`, and it does change a later `ADC` that was supposed to be binary.

An extra-life test that masks a saved score byte and compares it with `CMP` is a binary test of those bits. Reproduce the mask and the compare. Do not replace it with "the score is at least N" unless every value the mask accepts is exactly that threshold.

## Known pitfalls

- Adding 50 with a binary `+` and expecting the tens digit to roll at 100.
- Using `CMP` as if it honored `SED`.
- Treating a left shift of a small count as a decimal multiply once the count exceeds 9.

## References

- 6502 `SED`, `CLD`, `ADC`, `SBC`, and `CMP`
