"""Validate the source language and intermediate representation."""

from pathlib import Path
import unittest

from src.assembler import parse_program

EXAMPLE = Path("examples/specification.json")


class AssemblerTests(unittest.TestCase):
    """Check source validation and the specification's reference program."""

    def test_reference_fields(self):
        instructions = parse_program(EXAMPLE.read_text(encoding="utf-8"))
        fields = [(item.layout.opcode, *item.operands) for item in instructions]
        self.assertEqual(fields, [
            (138, 306, 813),
            (102, 385, 63),
            (6, 591, 805),
            (69, 87, 92, 390),
        ])

    def test_invalid_source(self):
        cases = [
            '{}', '[[]]', '[["other", 0, 0]]', '[["min", 0, 1]]',
            '[["load", -1, 0]]', '[["load", 4096, 0]]',
            '[["load", 0, 4194304]]', '[["read", true, 0]]',
        ]
        for source in cases:
            with self.subTest(source=source), self.assertRaises(ValueError):
                parse_program(source)
