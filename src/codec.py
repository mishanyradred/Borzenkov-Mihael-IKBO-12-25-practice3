"""Encode and decode the little-endian machine format."""

from .isa import Instruction, LAYOUTS, OPCODE_BITS

NAME_BY_OPCODE = {layout.opcode: name for name, layout in LAYOUTS.items()}


def encode_instruction(instruction):
    """Pack contiguous unsigned fields into the specified byte length."""
    layout = instruction.layout
    word = layout.opcode
    offset = OPCODE_BITS
    for value, width in zip(instruction.operands, layout.widths):
        word |= value << offset
        offset += width
    return word.to_bytes(layout.size, "little")


def decode_instruction(code, position):
    """Decode the instruction at a byte offset and return the next offset."""
    opcode = code[position]
    name = NAME_BY_OPCODE.get(opcode)
    if name is None:
        raise ValueError(f"unknown opcode 0x{opcode:02X} at byte {position}")
    layout = LAYOUTS[name]
    end = position + layout.size
    if end > len(code):
        raise ValueError(f"truncated {name} instruction at byte {position}")
    word = int.from_bytes(code[position:end], "little") >> OPCODE_BITS
    operands = []
    for width in layout.widths:
        operands.append(word & ((1 << width) - 1))
        word >>= width
    if word:
        raise ValueError(f"nonzero padding in {name} at byte {position}")
    return Instruction(name, tuple(operands)), end
