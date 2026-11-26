"""Parse JSON assembly programs from the command line."""

import argparse
import json
from pathlib import Path

from .codec import encode_instruction
from .isa import Instruction, LAYOUTS


def parse_instruction(record):
    """Validate an instruction record and create its intermediate form."""
    if not isinstance(record, list) or not record:
        raise ValueError("expected a nonempty instruction array")
    name, *operands = record
    if not isinstance(name, str) or name not in LAYOUTS:
        raise ValueError(f"unknown operation: {name!r}")
    widths = LAYOUTS[name].widths
    if len(operands) != len(widths):
        raise ValueError(f"{name} expects {len(widths)} operands")
    for field, value, width in zip("BCD", operands, widths):
        if type(value) is not int or not 0 <= value < (1 << width):
            message = f"field {field} must be an unsigned {width}-bit int"
            raise ValueError(message)
    return Instruction(name, tuple(operands))


def parse_program(source):
    """Translate JSON text into a sequence of validated instructions."""
    records = json.loads(source)
    if not isinstance(records, list):
        raise ValueError("expected an array of instructions")
    program = []
    for number, record in enumerate(records, start=1):
        try:
            program.append(parse_instruction(record))
        except ValueError as error:
            raise ValueError(f"instruction {number}: {error}") from error
    return program


def parse_options():
    """Read paths and the test-mode flag."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--test", action="store_true")
    return parser.parse_args()


def main():
    """Assemble a file and optionally print each instruction's bytes."""
    options = parse_options()
    try:
        program = parse_program(options.source.read_text(encoding="utf-8"))
        encoded = [encode_instruction(item) for item in program]
        options.output.parent.mkdir(parents=True, exist_ok=True)
        options.output.write_bytes(b"".join(encoded))
    except (OSError, ValueError) as error:
        raise SystemExit(f"error: {error}") from error
    print(f"Assembled instructions: {len(program)}")
    if options.test:
        for chunk in encoded:
            print(", ".join(f"0x{byte:02X}" for byte in chunk))



if __name__ == "__main__":
    main()
