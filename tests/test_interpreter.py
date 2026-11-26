"""Check instruction execution and XML output."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import xml.etree.ElementTree as xml

from src.assembler import parse_program
from src.codec import encode_instruction
from src.interpreter import run_program, save_dump


def run_example(name):
    """Assemble and run a JSON example."""
    path = Path("examples") / f"{name}.json"
    program = parse_program(path.read_text(encoding="utf-8"))
    return run_program(b"".join(map(encode_instruction, program)))


class InterpreterTests(unittest.TestCase):
    """Verify data memory behavior and malformed binary handling."""

    def test_array_copy_and_dump(self):
        memory = run_example("copy_array")
        self.assertEqual(memory[10:13], [11, 22, 33])
        self.assertEqual(memory[20:23], [11, 22, 33])
        with TemporaryDirectory() as directory:
            path = Path(directory) / "copy.xml"
            save_dump(memory, 20, 22, path)
            root = xml.parse(path).getroot()
        self.assertEqual(root.attrib, {"start": "20", "end": "22"})
        self.assertEqual(
            [(cell.get("address"), cell.text) for cell in root],
            [("20", "11"), ("21", "22"), ("22", "33")],
        )

    def test_minimum(self):
        memory = run_example("minimum")
        self.assertEqual(memory[10:12], [45, 12])
        self.assertEqual(memory[20:23], [12, 12, 45])

    def test_bad_binary(self):
        cases = [
            (b"\xff", "unknown opcode"),
            (bytes.fromhex("8a 00"), "truncated load"),
            (bytes.fromhex("8a 00 00 00 00 80"), "nonzero padding"),
        ]
        for code, message in cases:
            with self.subTest(code=code):
                with self.assertRaisesRegex(ValueError, message):
                    run_program(code)
