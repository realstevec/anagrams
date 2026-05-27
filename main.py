#!/usr/bin/env python3
"""Anagram lookup CLI."""

from __future__ import annotations

import argparse
import re
from pathlib import Path


def normalize_word(word: str) -> str:
    """Return a normalized representation of a word for anagram comparison."""
    cleaned = re.sub(r"[^A-Za-z0-9]", "", word.lower())
    return "".join(sorted(cleaned))


def load_dictionary(path: Path) -> list[str]:
    """Load a list of words from a dictionary file."""
    if not path.exists():
        raise FileNotFoundError(path)

    words: list[str] = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            value = line.strip()
            if value:
                words.append(value)
    return words


def find_anagrams(word: str, dictionary: list[str]) -> list[str]:
    """Return a list of anagram matches for word from the dictionary."""
    normalized = normalize_word(word)
    return [candidate for candidate in dictionary if normalize_word(candidate) == normalized and candidate.lower() != word.lower()]


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Find anagrams for a word in a dictionary file.")
    parser.add_argument("word", help="Word to search for anagrams")
    parser.add_argument(
        "--dictionary",
        default=Path(__file__).with_name("dictionary.txt"),
        type=Path,
        help="Path to a dictionary file (one word per line)",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)

    try:
        dictionary = load_dictionary(args.dictionary)
    except FileNotFoundError as exc:
        print(f"Dictionary file not found: {exc}")
        raise SystemExit(2)

    matches = find_anagrams(args.word, dictionary)
    if matches:
        print(f'Anagrams for "{args.word}" found in {args.dictionary}:')
        for match in sorted(matches):
            print(f"- {match}")
        raise SystemExit(0)

    print(f'No anagrams found for "{args.word}" in {args.dictionary}.')
    raise SystemExit(1)


if __name__ == "__main__":
    main()
