"""Run binary VM programs and export a range of data memory as XML."""

import argparse
from pathlib import Path
import xml.etree.ElementTree as xml

from .codec import decode_instruction
from .isa import MEMORY_SIZE


def execute(instruction, memory):
    """Apply the instruction to data memory."""
    field_b, field_c, *other_fields = instruction.operands
    if instruction.name == "load":
        memory[field_b] = field_c
    elif instruction.name == "read":
        memory[field_c] = memory[field_b]
    elif instruction.name == "write":
        memory[field_b] = memory[field_c]
    elif instruction.name == "min":
        (field_d,) = other_fields
        memory[field_c] = min(memory[field_b], memory[field_d])


def run_program(code):
    """Fetch, decode, and execute instructions using separate data memory."""
    memory = [0] * MEMORY_SIZE
    position = 0
    while position < len(code):
        instruction, position = decode_instruction(code, position)
        execute(instruction, memory)
    return memory


def save_dump(memory, start, end, output):
    """Save the inclusive address range with one XML element per cell."""
    root = xml.Element("memory", start=str(start), end=str(end))
    for address in range(start, end + 1):
        cell = xml.SubElement(root, "cell", address=str(address))
        cell.text = str(memory[address])
    xml.indent(root)
    output.parent.mkdir(parents=True, exist_ok=True)
    xml.ElementTree(root).write(output, encoding="utf-8", xml_declaration=True)


def parse_options():
    """Validate file paths and the inclusive bounds of the dump."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("start", type=int)
    parser.add_argument("end", type=int)
    options = parser.parse_args()
    if not 0 <= options.start <= options.end < MEMORY_SIZE:
        parser.error(f"expected 0 <= start <= end <= {MEMORY_SIZE - 1}")
    return options


def main():
    """Execute the binary program and save the requested data cells."""
    options = parse_options()
    try:
        memory = run_program(options.binary.read_bytes())
        save_dump(memory, options.start, options.end, options.output)
    except (OSError, ValueError) as error:
        raise SystemExit(f"error: {error}") from error


if __name__ == "__main__":
    main()
