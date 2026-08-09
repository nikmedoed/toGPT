import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import pyperclip

import toGPT


class CliTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        (self.root / "example.txt").write_text("hello", encoding="utf-8")

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_stdout_does_not_use_clipboard(self):
        stdout = io.StringIO()
        with mock.patch.object(toGPT.pyperclip, "copy") as copy, contextlib.redirect_stdout(stdout):
            result = toGPT.main(["--content", "--stdout", str(self.root / "example.txt")])

        self.assertEqual(result, 0)
        self.assertIn("hello", stdout.getvalue())
        copy.assert_not_called()

    def test_clipboard_receives_output(self):
        with mock.patch.object(toGPT.pyperclip, "copy") as copy:
            result = toGPT.main(["--content", str(self.root / "example.txt")])

        self.assertEqual(result, 0)
        self.assertIn("hello", copy.call_args.args[0])

    def test_clipboard_confirmation_supports_cp1252_stdout(self):
        output = io.BytesIO()
        stdout = io.TextIOWrapper(output, encoding="cp1252")

        with mock.patch.object(toGPT.pyperclip, "copy"), contextlib.redirect_stdout(stdout):
            result = toGPT.main(["--content", str(self.root / "example.txt")])
        stdout.flush()

        self.assertEqual(result, 0)
        self.assertIn(b"File contents copied", output.getvalue())

    def test_clipboard_error_suggests_stdout(self):
        stderr = io.StringIO()
        error = pyperclip.PyperclipException("no backend")
        with mock.patch.object(toGPT.pyperclip, "copy", side_effect=error), contextlib.redirect_stderr(stderr):
            result = toGPT.main(["--content", str(self.root / "example.txt")])

        self.assertEqual(result, 2)
        self.assertIn("--stdout", stderr.getvalue())

    def test_missing_path_fails(self):
        with contextlib.redirect_stdout(io.StringIO()):
            result = toGPT.main(["--content", str(self.root / "missing.txt")])

        self.assertEqual(result, 1)


if __name__ == "__main__":
    unittest.main()
