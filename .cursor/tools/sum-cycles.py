# Sum one path through a DASM listing.
# Lengths are NMOS 6502. Page-cross on a taken branch uses the program counter in the listing.
# A STA WSYNC stall uses the scanline position, from frame-structure.md.

import argparse
import re
import sys

SCANLINE = 76
TOKEN = re.compile(r"[A-Za-z_.][A-Za-z0-9_.]*")
HEX_ADDR = re.compile(r"^\s*(\d+)\s+([0-9a-fA-F]+)\s+(.*)$")
HEX_BYTE = re.compile(r"^[0-9a-fA-F]{2}$")

BRANCHES = {"BCC", "BCS", "BEQ", "BNE", "BMI", "BPL", "BVC", "BVS"}
READS = {"LDA", "LDX", "LDY", "ADC", "SBC", "AND", "ORA", "EOR", "CMP", "CPX", "CPY", "BIT"}

# (mnemonic, mode) -> cycles. Indexed reads add one only when --cross names that instruction.
CYCLES = {}


def add(mnemonics, modes, cycles):
    for mnemonic in mnemonics:
        for mode in modes:
            CYCLES[(mnemonic, mode)] = cycles


add(["NOP", "CLC", "SEC", "CLI", "SEI", "CLD", "SED", "CLV", "TAX", "TAY", "TXA", "TYA", "TSX", "TXS", "INX", "DEX", "INY", "DEY"], ["imp"], 2)
add(["PHA", "PHP"], ["imp"], 3)
add(["PLA", "PLP"], ["imp"], 4)
add(["RTS", "RTI"], ["imp"], 6)
add(["ASL", "LSR", "ROL", "ROR"], ["acc"], 2)
add(["LDA", "LDX", "LDY", "ADC", "SBC", "AND", "ORA", "EOR", "CMP", "CPX", "CPY"], ["imm"], 2)
add(["LDA", "LDX", "LDY", "ADC", "SBC", "AND", "ORA", "EOR", "CMP", "CPX", "CPY", "BIT"], ["zp"], 3)
add(["STA", "STX", "STY"], ["zp"], 3)
add(["INC", "DEC", "ASL", "LSR", "ROL", "ROR"], ["zp"], 5)
add(["LDA", "LDY", "ADC", "SBC", "AND", "ORA", "EOR", "CMP", "STY", "INC", "DEC", "ASL", "LSR", "ROL", "ROR"], ["zpx"], 4)
add(["INC", "DEC", "ASL", "LSR", "ROL", "ROR"], ["zpx"], 6)
add(["STA"], ["zpx"], 4)
add(["LDX", "STX"], ["zpy"], 4)
add(["LDA", "LDX", "LDY", "ADC", "SBC", "AND", "ORA", "EOR", "CMP", "CPX", "CPY", "BIT"], ["abs"], 4)
add(["STA", "STX", "STY"], ["abs"], 4)
add(["INC", "DEC", "ASL", "LSR", "ROL", "ROR"], ["abs"], 6)
add(["JMP"], ["abs"], 3)
add(["JSR"], ["abs"], 6)
add(["LDA", "LDY", "ADC", "SBC", "AND", "ORA", "EOR", "CMP"], ["absx"], 4)
add(["STA"], ["absx", "absy"], 5)
add(["INC", "DEC", "ASL", "LSR", "ROL", "ROR"], ["absx"], 7)
add(["LDA", "LDX", "ADC", "SBC", "AND", "ORA", "EOR", "CMP"], ["absy"], 4)
add(["JMP"], ["ind"], 5)
add(["LDA", "ADC", "SBC", "AND", "ORA", "EOR", "CMP", "STA"], ["indx"], 6)
add(["LDA", "ADC", "SBC", "AND", "ORA", "EOR", "CMP"], ["indy"], 5)
add(["STA"], ["indy"], 6)

MNEMONICS = {mnemonic for mnemonic, _mode in CYCLES} | BRANCHES


class ListingError(Exception):
    pass


class Instruction:
    def __init__(self, pc, mnemonic, operand, length, mode):
        self.pc = pc
        self.mnemonic = mnemonic
        self.operand = operand
        self.length = length
        self.mode = mode

    def target(self):
        if self.operand.startswith("$"):
            return int(self.operand[1:], 16)
        name = TOKEN.match(self.operand)
        if not name:
            raise ListingError(f"${self.pc:04X} {self.mnemonic} has no label target")
        return name.group(0)


def strip_comment(text):
    out = []
    quote = False
    for char in text:
        if char == '"':
            quote = not quote
        if char == ";" and not quote:
            break
        out.append(char)
    return "".join(out).strip()


def parse_listing(text):
    labels = {}
    instructions = {}
    for raw in text.splitlines():
        match = HEX_ADDR.match(raw.rstrip("\n"))
        if not match:
            continue
        address = int(match.group(2), 16)
        if address > 0xFFFF:
            continue
        parts = match.group(3).split()
        obj = []
        index = 0
        while index < len(parts) and HEX_BYTE.match(parts[index]) and len(obj) < 3:
            obj.append(parts[index])
            index += 1
        source = strip_comment(" ".join(parts[index:]))
        if not source:
            continue
        tokens = source.split()
        mnemonic_at = 0
        if tokens[0].upper() not in MNEMONICS:
            if len(tokens) > 1 and (tokens[1].upper() in MNEMONICS or tokens[1].upper() == "SUBROUTINE"):
                labels[tokens[0]] = address
                mnemonic_at = 1
            elif len(obj) == 0:
                labels[tokens[0]] = address
                continue
            else:
                continue
        if mnemonic_at >= len(tokens):
            continue
        mnemonic = tokens[mnemonic_at].upper()
        operand = " ".join(tokens[mnemonic_at + 1:])
        if mnemonic in BRANCHES:
            mode = "rel"
        else:
            mode = addressing_mode(mnemonic, operand, len(obj))
            if mode is None:
                continue
        if (mnemonic, mode) not in CYCLES and mode != "rel":
            raise ListingError(f"${address:04X} {mnemonic} {operand} has no cycle rule")
        instructions[address] = Instruction(address, mnemonic, operand, len(obj), mode)
    return labels, instructions


def addressing_mode(mnemonic, operand, length):
    if length == 1:
        if mnemonic in {"ASL", "LSR", "ROL", "ROR"}:
            return "acc"
        return "imp"
    if length == 2 and operand.startswith("#"):
        return "imm"
    if operand.startswith("(") and operand.endswith(",X)"):
        return "indx"
    if operand.startswith("(") and ",Y" in operand:
        return "indy" if length == 2 else None
    if operand.startswith("("):
        return "ind"
    indexed_x = operand.upper().endswith(",X")
    indexed_y = operand.upper().endswith(",Y")
    if length == 2 and indexed_x:
        return "zpx"
    if length == 2 and indexed_y:
        return "zpy"
    if length == 2:
        return "zp"
    if length == 3 and indexed_x:
        return "absx"
    if length == 3 and indexed_y:
        return "absy"
    if length == 3:
        return "abs"
    return None


def wsync_cycles(beam):
    position = beam
    write_at = None
    for index in range(3):
        if index == 2:
            write_at = position
        position += 1
        if position == SCANLINE:
            position = 0
    if write_at == 0:
        return 3 + 75
    stall = 0 if position == 0 else SCANLINE - position
    return 3 + stall


def instruction_cycles(instruction, beam, taken, labels, cross):
    if instruction.mnemonic == "STA" and instruction.operand.split(",")[0].strip().upper() == "WSYNC":
        return wsync_cycles(beam), 0, False
    if instruction.mode == "rel":
        if not taken:
            return 2, (beam + 2) % SCANLINE, False
        target = resolve(instruction, labels)
        following = instruction.pc + instruction.length
        cycles = 4 if (following & 0xFF00) != (target & 0xFF00) else 3
        return cycles, (beam + cycles) % SCANLINE, False
    cycles = CYCLES[(instruction.mnemonic, instruction.mode)]
    warned = False
    if instruction.mode in {"absx", "absy", "indy"} and instruction.mnemonic in READS:
        if instruction.pc in cross:
            cycles += 1
        else:
            warned = True
    return cycles, (beam + cycles) % SCANLINE, warned


def resolve(instruction, labels):
    target = instruction.target()
    if isinstance(target, int):
        return target
    if target not in labels:
        raise ListingError(f"${instruction.pc:04X} {instruction.mnemonic} targets unknown label {target}")
    return labels[target]


def parse_take(values):
    takes = {}
    for value in values:
        name, _, count = value.partition(":")
        takes[name] = None if count == "" else int(count)
    return takes


def branch_taken(instruction, takes):
    if instruction.mnemonic == "JMP":
        return True
    if instruction.mode != "rel":
        return False
    name = instruction.target()
    if not isinstance(name, str) or name not in takes:
        return False
    remaining = takes[name]
    if remaining is None:
        return True
    if remaining <= 0:
        return False
    takes[name] = remaining - 1
    return True


def point(name, labels):
    if name in labels:
        return labels[name]
    text = name[1:] if name.startswith("$") else name
    if re.fullmatch(r"[0-9a-fA-F]{4}", text):
        return int(text, 16)
    raise ListingError(f"unknown label {name}")


def sum_path(labels, instructions, start, end, beam, takes, cross, trace):
    pc = point(start, labels)
    end_pc = point(end, labels)
    total = 0
    stack = []
    warnings = []
    for _ in range(100000):
        if pc not in instructions:
            raise ListingError(f"no instruction at ${pc:04X}")
        instruction = instructions[pc]
        taken = branch_taken(instruction, takes)
        cycles, beam, warn = instruction_cycles(instruction, beam, taken, labels, cross)
        if warn:
            warnings.append(instruction.pc)
        total += cycles
        if trace:
            print(f"${instruction.pc:04X} {instruction.mnemonic} {instruction.operand} +{cycles} total={total} beam={beam}")
        if pc == end_pc:
            return total, beam, warnings
        if instruction.mnemonic == "JSR":
            stack.append(pc + instruction.length)
            pc = resolve(instruction, labels)
        elif instruction.mnemonic == "RTS":
            if not stack:
                raise ListingError(f"RTS at ${pc:04X} with no JSR on this path")
            pc = stack.pop()
        elif instruction.mnemonic == "JMP" or (instruction.mode == "rel" and taken):
            pc = resolve(instruction, labels)
        else:
            pc = pc + instruction.length
    raise ListingError("path did not reach the end label")


def cross_set(values, labels):
    found = set()
    for value in values:
        if value in labels:
            found.add(labels[value])
        else:
            found.add(int(value, 16))
    return found


def run(listing, start, end, beam, takes, cross, budget, trace):
    labels, instructions = parse_listing(listing)
    total, beam_after, warnings = sum_path(labels, instructions, start, end, beam, takes, cross, trace)
    for pc in warnings:
        print(f"warning: indexed read at ${pc:04X} was not given --cross", file=sys.stderr)
    print(f"cycles: {total}")
    print(f"beam: {beam_after}")
    if budget is not None:
        print(f"slack: {budget - total}")
        print(f"inside: {'yes' if total <= budget else 'no'}")
    return total


def self_test():
    listing = """
      1  f000                  start
      2  f000             a9 00        LDA #0
      3  f002                  sync
      4  f002             85 02        STA WSYNC
      5  f0fd                  cross
      6  f0fd             d0 01        BNE far
      7  f0ff             ea           NOP
      8  f100                  far
      9  f100             ea           NOP
     10  f200                  loop
     11  f200             ea           NOP
     12  f201             d0 fd        BNE loop
     13  f203                  done
     14  f203             ea           NOP
     15  f300                  store
     16  f300             99 80 00      STA $80,Y
     17  f303                  stored
     18  f303             ea           NOP
     19  f400                  edge
     20  f400             85 02        STA WSYNC
"""
    labels, instructions = parse_listing(listing)
    total, beam, warnings = sum_path(labels, instructions, "start", "sync", 0, {}, set(), False)
    expect(total, 76, "lda plus wsync")
    expect(beam, 0, "beam after wsync")
    total, beam, _warnings = sum_path(labels, instructions, "edge", "edge", 0, {}, set(), False)
    expect(total, 76, "wsync from beam 0")
    expect(beam, 0, "beam after wsync from beam 0")
    total, _, _ = sum_path(labels, instructions, "cross", "cross", 0, {"far": None}, set(), False)
    expect(total, 4, "page-cross branch")
    total, _, _ = sum_path(labels, instructions, "cross", "cross", 0, {}, set(), False)
    expect(total, 2, "branch not taken")
    total, _, _ = sum_path(labels, instructions, "loop", "done", 0, {"loop": 2}, set(), False)
    expect(total, 16, "loop taken twice")
    total, _, warnings = sum_path(labels, instructions, "store", "stored", 0, {}, set(), False)
    expect(total, 7, "sta abs,y is 5")
    expect(warnings, [], "store does not warn")
    total, beam, _ = sum_path(labels, instructions, "edge", "edge", 74, {}, set(), False)
    expect(total, 78, "wsync write on beam 0")
    expect(beam, 0, "beam after late wsync")
    print("self-test: ok")


def expect(actual, wanted, name):
    if actual != wanted:
        raise SystemExit(f"self-test failed: {name}: {actual} != {wanted}")


def main():
    parser = argparse.ArgumentParser(description="Sum CPU cycles for one path in a DASM listing.")
    parser.add_argument("listing", nargs="?")
    parser.add_argument("--from", dest="start")
    parser.add_argument("--to", dest="end")
    parser.add_argument("--beam", type=int, default=0)
    parser.add_argument("--take", action="append", default=[])
    parser.add_argument("--cross", action="append", default=[])
    parser.add_argument("--budget", type=int)
    parser.add_argument("--trace", action="store_true")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    if not args.listing or not args.start or not args.end:
        parser.error("listing, --from, and --to are required")
    with open(args.listing, encoding="utf-8") as handle:
        text = handle.read()
    labels, _ = parse_listing(text)
    try:
        run(text, args.start, args.end, args.beam, parse_take(args.take), cross_set(args.cross, labels), args.budget, args.trace)
    except ListingError as error:
        raise SystemExit(f"error: {error}") from error


if __name__ == "__main__":
    main()
