"""Encode and decode Base64 URL-safe binary data."""

from __future__ import annotations

import argparse
import base64
import binascii
import sys
from pathlib import Path


def encode(data: bytes, padding: bool = False) -> bytes:
    """Return URL-safe Base64 bytes, omitting '=' padding by default."""
    encoded = base64.urlsafe_b64encode(data)
    return encoded if padding else encoded.rstrip(b"=")


def decode(token: bytes) -> bytes:
    """Decode URL-safe Base64, accepting optional but valid padding."""
    try:
        text = token.decode("ascii")
    except UnicodeDecodeError as exc:
        raise ValueError("encoded input must contain ASCII Base64 characters only") from exc
    if any(char.isspace() for char in text):
        raise ValueError("whitespace is not allowed in encoded input")
    has_standard_symbols = any(char in "+/" for char in text)
    has_url_symbols = any(char in "-_" for char in text)
    if has_standard_symbols and has_url_symbols:
        raise ValueError("standard Base64 and Base64URL alphabets cannot be mixed")
    unpadded = text.rstrip("=")
    supplied_padding = len(text) - len(unpadded)
    if supplied_padding > 2 or "=" in unpadded:
        raise ValueError("padding is only allowed at the end and may contain at most two '=' characters")
    if len(unpadded) % 4 == 1:
        raise ValueError("invalid Base64URL length")
    required_padding = (-len(unpadded)) % 4
    if supplied_padding and supplied_padding != required_padding:
        raise ValueError("incorrect Base64URL padding")
    normalized = unpadded.replace("-", "+").replace("_", "/") + ("=" * required_padding)
    try:
        return base64.b64decode(normalized, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise ValueError(f"invalid Base64URL data: {exc}") from exc


def _read(path: str) -> bytes:
    return sys.stdin.buffer.read() if path == "-" else Path(path).read_bytes()


def _write(path: str, data: bytes) -> None:
    if path == "-":
        sys.stdout.buffer.write(data)
    else:
        Path(path).write_bytes(data)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Encode or decode Base64URL without external dependencies.")
    subparsers = parser.add_subparsers(dest="command", required=True)
    encoder = subparsers.add_parser("encode", help="encode binary input")
    encoder.add_argument("input", help="input file path or - for stdin")
    encoder.add_argument("output", help="output file path or - for stdout")
    encoder.add_argument("--padding", action="store_true", help="retain standard '=' padding")
    decoder = subparsers.add_parser("decode", help="decode Base64URL input")
    decoder.add_argument("input", help="ASCII token file path or - for stdin")
    decoder.add_argument("output", help="binary output file path or - for stdout")
    args = parser.parse_args(argv)
    try:
        data = _read(args.input)
        result = encode(data, args.padding) if args.command == "encode" else decode(data)
        _write(args.output, result)
    except (OSError, ValueError) as exc:
        print(f"base64url-codec: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
