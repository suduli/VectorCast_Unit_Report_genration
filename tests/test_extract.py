import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import Unit_Test_Report_generator as gen  # noqa: E402

SCRIPT = "-- Subprogram: init\n-- Subprogram: run\n-- Subprogram: init\n"


class ExtractTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.old = os.getcwd()
        os.chdir(self.dir.name)
        with mock.patch.object(gen.UnitTestReportGenerator, "_validate_vcast_installation"):
            self.g = gen.UnitTestReportGenerator("clicast")
        self.g.environment_name = "ENV"

    def tearDown(self):
        os.chdir(self.old)
        self.dir.cleanup()

    def test_duplicates_listed_once_and_source_unchanged(self):
        Path("ENV.tst").write_text(SCRIPT)
        self.assertEqual(self.g._extract_function_names(), ["init", "run"])
        self.assertEqual(Path("ENV.tst").read_text(), SCRIPT)

    def test_existing_copy_file_is_not_touched(self):
        Path("ENV.tst").write_text(SCRIPT)
        Path("ENV_copy.tst").write_text("my own file")
        self.g._extract_function_names()
        self.g._cleanup_temporary_files()
        self.assertEqual(Path("ENV_copy.tst").read_text(), "my own file")

    def test_invalid_utf8_stops_instead_of_dropping_bytes(self):
        Path("ENV.tst").write_bytes(b"-- Subprogram: f\xffoo\n")
        with self.assertRaises(SystemExit):
            self.g._extract_function_names()


if __name__ == "__main__":
    unittest.main()
