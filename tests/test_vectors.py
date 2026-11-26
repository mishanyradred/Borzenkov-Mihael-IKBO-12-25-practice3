"""Run the assembler and interpreter commands on all vector examples."""

from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
import xml.etree.ElementTree as xml


class VectorTests(unittest.TestCase):
    """Compare each full XML vector dump to its expected result."""

    def test_vector_examples(self):
        expected = {
            "mixed": [0, 1, 96, 97, 97, 97, 97, 42, 97],
            "small": [9, 8, 7, 6, 5, 4, 3, 2, 1],
            "large": [97] * 9,
        }
        addresses = list(range(100, 109))
        with TemporaryDirectory() as directory:
            binary = Path(directory) / "vector.bin"
            dump = Path(directory) / "vector.xml"
            for name, values in expected.items():
                with self.subTest(name=name):
                    self.check_vector(name, binary, dump, addresses, values)

    def check_vector(self, name, binary, dump, addresses, values):
        """Execute one program through the CLI and verify its XML cells."""
        source = f"examples/vector_{name}.json"
        result = subprocess.run(
            ["./run.sh", "assemble", source, str(binary)],
            check=True, capture_output=True, text=True,
        )
        self.assertEqual(result.stdout.strip(), "Assembled instructions: 19")
        subprocess.run(
            ["./run.sh", "interpret", str(binary), str(dump), "100", "108"],
            check=True,
        )
        root = xml.parse(dump).getroot()
        cells = [(int(cell.attrib["address"]), int(cell.text)) for cell in root]
        self.assertEqual(cells, list(zip(addresses, values)))
