"""Encode instruction fields in the little-endian machine format."""

from .isa import OPCODE_BITS


def encode_instruction(instruction):
    """Pack contiguous unsigned fields into the specified byte length."""
    layout = instruction.layout
    word = layout.opcode
    offset = OPCODE_BITS
    for value, width in zip(instruction.operands, layout.widths):
        word |= value << offset
        offset += width
    return word.to_bytes(layout.size, "little")
