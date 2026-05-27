# anagrams

A small Python command-line program that checks whether a single word has an anagram in a dictionary file.

## Usage

```powershell
cd "c:\stc work stuff\code repos\anagrams"
python main.py listen
```

By default, the program searches `dictionary.txt` in the same folder.

## Example

```powershell
python main.py listen
```

## Custom dictionary file

```powershell
python main.py listen --dictionary "c:\path\to\dictionary.txt"
```

## Running tests

```powershell
cd "c:\stc work stuff\code repos\anagrams"
python -m unittest test_anagrams.py
```
