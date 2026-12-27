# Base64URL Codec

Encode binary input as URL-safe Base64 or decode Base64URL back to its original bytes. Padding is omitted by default and can be retained with `--padding`. The decoder accepts either the URL-safe or standard Base64 alphabet, with optional correct padding; a token cannot mix their distinct symbols. Input and output may be file paths or `-` for standard streams.

## Requirements

- Python 3.11 or later
- No dependencies or network access

## Usage

```powershell
py base64url_codec.py encode input.bin token.txt
py base64url_codec.py encode input.bin token.txt --padding
py base64url_codec.py decode token.txt output.bin
Get-Content input.bin -Raw -AsByteStream | py base64url_codec.py encode - -
```

The program treats all inputs and outputs as bytes. If the source is text, provide UTF-8 bytes; the tool does not guess or alter character encodings. Invalid characters, whitespace, and incorrect padding return exit code `2` without writing decoded output.

## Tests

```powershell
py -3.12 -m unittest discover -s tests -v
py -3.11 -m unittest discover -s tests -v
```
