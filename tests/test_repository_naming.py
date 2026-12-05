"""Tests for the repository-wide path naming conventions."""
import tempfile
import unittest
from pathlib import Path

from tools.check_terminology import valid_directory, valid_filename


class RepositoryNamingTests(unittest.TestCase):
    def test_document_names(self):
        self.assertTrue(valid_filename("docs/software-requirements.pdf"))
        self.assertTrue(valid_filename("docs/adr/ADR-0001-interface-contract.md"))
        self.assertFalse(valid_filename("docs/Software Requirements.md"))

    def test_source_names(self):
        self.assertTrue(valid_filename("src/vehicle_controller.cpp"))
        self.assertTrue(valid_filename("src/services/__init__.py"))
        self.assertFalse(valid_filename("src/VehicleController.cpp"))
        self.assertFalse(valid_filename("src/vehicle-controller.py"))

    def test_directory_names(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertTrue(valid_directory(root, "docs/5.0.0"))
            self.assertTrue(valid_directory(root, "docs/system-architecture"))
            self.assertFalse(valid_directory(root, "docs/SoftwareDesign"))
            self.assertFalse(valid_directory(root, "docs/not_a_package"))
            (root / "local_exchange").mkdir()
            (root / "local_exchange/__init__.py").touch()
            self.assertTrue(valid_directory(root, "local_exchange"))

    def test_toolchain_names(self):
        self.assertTrue(valid_filename("src/CMakeLists.txt"))
        self.assertTrue(valid_filename("LICENSES/MIT.txt"))
        self.assertTrue(valid_filename("simulation/renode/nucleo_h743zi.repl"))
        self.assertFalse(valid_filename("docs/nucleo_h743zi.repl"))
