import unittest

from base64url_codec import decode, encode


class CodecTests(unittest.TestCase):
    def test_url_alphabet(self):
        self.assertEqual(encode(b"\xfb\xff"), b"-_8")

    def test_padding_omitted_by_default(self):
        self.assertEqual(encode(b"f"), b"Zg")

    def test_optional_padding(self):
        self.assertEqual(encode(b"f", padding=True), b"Zg==")

    def test_decode_padded(self):
        self.assertEqual(decode(b"Zg=="), b"f")

    def test_decode_unpadded(self):
        self.assertEqual(decode(b"Zg"), b"f")

    def test_decode_standard_alphabet(self):
        self.assertEqual(decode(b"+/8="), b"\xfb\xff")

    def test_reject_mixed_alphabets(self):
        for token in (b"-/8", b"+_8"):
            with self.subTest(token=token), self.assertRaisesRegex(ValueError, "cannot be mixed"):
                decode(token)

    def test_round_trip_binary(self):
        sample = bytes(range(256))
        self.assertEqual(decode(encode(sample)), sample)

    def test_empty_data(self):
        self.assertEqual(encode(b""), b"")
        self.assertEqual(decode(b""), b"")

    def test_invalid_length(self):
        with self.assertRaisesRegex(ValueError, "length"):
            decode(b"A")

    def test_invalid_character(self):
        with self.assertRaisesRegex(ValueError, "invalid Base64URL"):
            decode(b"Zm$=")

    def test_incorrect_padding(self):
        with self.assertRaisesRegex(ValueError, "padding"):
            decode(b"Zg=")

    def test_embedded_padding(self):
        with self.assertRaisesRegex(ValueError, "only allowed at the end"):
            decode(b"Z=g=")

    def test_non_ascii_token(self):
        with self.assertRaisesRegex(ValueError, "ASCII"):
            decode("東京".encode("utf-8"))

    def test_whitespace_rejected(self):
        with self.assertRaisesRegex(ValueError, "whitespace"):
            decode(b"Z g=")


if __name__ == "__main__":
    unittest.main()
