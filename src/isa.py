"""Instruction layouts for the variant 3 virtual machine."""

from dataclasses import dataclass

OPCODE_BITS = 8
ADDRESS_BITS = 12
CONSTANT_BITS = 22
MEMORY_SIZE = 1 << ADDRESS_BITS


@dataclass(frozen=True)
class Layout:
    """Opcode, byte length, and widths of fields following the opcode."""

    opcode: int
    size: int
    widths: tuple[int, ...]


LAYOUTS = {
    "load": Layout(138, 6, (ADDRESS_BITS, CONSTANT_BITS)),
    "read": Layout(102, 4, (ADDRESS_BITS, ADDRESS_BITS)),
    "write": Layout(6, 4, (ADDRESS_BITS, ADDRESS_BITS)),
    "min": Layout(69, 6, (ADDRESS_BITS, ADDRESS_BITS, ADDRESS_BITS)),
}


@dataclass(frozen=True)
class Instruction:
    """An instruction name and its operands in field order."""

    name: str
    operands: tuple[int, ...]

    @property
    def layout(self):
        """Return the instruction's machine layout."""
        return LAYOUTS[self.name]
