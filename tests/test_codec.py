"""Compare assembled bytes to the reference instruction encodings."""

from pathlib import Path
import unittest

from src.assembler import parse_program
from src.codec import encode_instruction


class CodecTests(unittest.TestCase):
    """Check every opcode against the independent reference bytes."""

    def test_reference_bytes(self):
        example = Path("examples/specification.json")
        program = parse_program(example.read_text(encoding="utf-8"))
        self.assertEqual([encode_instruction(item) for item in program], [
            bytes.fromhex("8A 32 D1 32 00 00"),
            bytes.fromhex("66 81 F1 03"),
            bytes.fromhex("06 4F 52 32"),
            bytes.fromhex("45 57 C0 05 86 01"),
        ])
