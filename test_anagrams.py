import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import main


class TestAnagrams(unittest.TestCase):
    def create_temp_dictionary(self, contents: str) -> Path:
        temp_file = tempfile.NamedTemporaryFile("w", delete=False, suffix=".txt", encoding="utf-8")
        temp_file.write(contents)
        temp_file.close()
        return Path(temp_file.name)

    def test_normalize_word_ignores_punctuation_and_case(self):
        self.assertEqual(main.normalize_word("Dormitory"), main.normalize_word("dirty room"))
        self.assertEqual(main.normalize_word("Listen!"), main.normalize_word("Silent"))

    def test_find_anagrams_returns_matching_words(self):
        dictionary = ["listen", "silent", "enlist", "inlets", "google"]
        matches = main.find_anagrams("listen", dictionary)
        self.assertCountEqual(matches, ["silent", "enlist", "inlets"])

    def test_find_anagrams_excludes_exact_same_word(self):
        dictionary = ["listen", "silent"]
        matches = main.find_anagrams("listen", dictionary)
        self.assertEqual(matches, ["silent"])

    def test_load_dictionary_strips_empty_lines_and_preserves_words(self):
        sample = "listen\n\nsilent\n  \nenlist\n"
        dictionary_path = self.create_temp_dictionary(sample)
        try:
            words = main.load_dictionary(dictionary_path)
            self.assertEqual(words, ["listen", "silent", "enlist"])
        finally:
            dictionary_path.unlink(missing_ok=True)

    def test_load_dictionary_missing_file_raises(self):
        missing_path = Path(tempfile.gettempdir()) / "no-such-dictionary-file.txt"
        if missing_path.exists():
            missing_path.unlink()
        with self.assertRaises(FileNotFoundError):
            main.load_dictionary(missing_path)

    def test_cli_finds_anagrams(self):
        dictionary_path = self.create_temp_dictionary("listen\nsilent\nenlist\n")
        try:
            args = ["listen", "--dictionary", str(dictionary_path)]
            with redirect_stdout(io.StringIO()) as output:
                with self.assertRaises(SystemExit) as context:
                    main.main(args)
            self.assertEqual(context.exception.code, 0)
            self.assertIn("Anagrams for \"listen\" found", output.getvalue())
            self.assertIn("silent", output.getvalue())
            self.assertIn("enlist", output.getvalue())
        finally:
            dictionary_path.unlink(missing_ok=True)

    def test_cli_reports_no_anagrams(self):
        dictionary_path = self.create_temp_dictionary("hello\nworld\npython\n")
        try:
            args = ["listen", "--dictionary", str(dictionary_path)]
            with redirect_stdout(io.StringIO()) as output:
                with self.assertRaises(SystemExit) as context:
                    main.main(args)
            self.assertEqual(context.exception.code, 1)
            self.assertIn("No anagrams found for \"listen\"", output.getvalue())
        finally:
            dictionary_path.unlink(missing_ok=True)

    def test_cli_missing_dictionary_exits_with_error(self):
        missing_path = Path(tempfile.gettempdir()) / "missing-dictionary.txt"
        if missing_path.exists():
            missing_path.unlink()
        args = ["listen", "--dictionary", str(missing_path)]
        with redirect_stdout(io.StringIO()) as output:
            with self.assertRaises(SystemExit) as context:
                main.main(args)
        self.assertEqual(context.exception.code, 2)
        self.assertIn("Dictionary file not found", output.getvalue())

    def test_cli_missing_word_argument_exits_with_error(self):
        args: list[str] = []
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as context:
                main.main(args)
        self.assertEqual(context.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
