import unittest

from chunking import text_splitter


class TextSplitterTests(unittest.TestCase):
    def test_splits_text_with_overlap(self):
        self.assertEqual(
            text_splitter("abcdefghij", chunk_size=4, chunk_overlap=1),
            ["abcd", "defg", "ghij"],
        )

    def test_rejects_invalid_chunk_sizes(self):
        for chunk_size, chunk_overlap in ((0, 0), (4, -1), (4, 4)):
            with self.subTest(chunk_size=chunk_size, chunk_overlap=chunk_overlap):
                with self.assertRaises(ValueError):
                    text_splitter("text", chunk_size, chunk_overlap)


if __name__ == "__main__":
    unittest.main()
