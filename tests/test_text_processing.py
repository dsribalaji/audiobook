"""Tests for the text handling behind the audiobook pipeline.

Both functions are pure, so these run without pdfplumber, edge-tts or any
network access.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import extract  # noqa: E402
import tts_convert  # noqa: E402

ENGLISH = [
    "The quick brown fox jumps over the lazy dog under the bridge.",
    "Most of the decisions were made by the committee.",
    "This is a simple sentence about nothing in particular.",
    "Our cost estimate was posted on those pages yesterday.",
]


def test_plain_english_is_english():
    for sample in ENGLISH:
        assert extract.detect_language(sample) == "en", sample


def test_scripts_are_detected():
    cases = {
        "Der Hund ist klein und das ist gut.": "de",
        "Les enfants sont dans le jardin.": "fr",
        "Los libros están sobre la mesa.": "es",
        "Это простой тест для проверки.": "ru",
        "这是一个简单的测试句子。": "zh",
        "これは日本語のテストです。": "ja",
        "هذا اختبار بسيط للغة العربية.": "ar",
        "यह एक सरल परीक्षण है।": "hi",
    }
    for sample, expected in cases.items():
        assert extract.detect_language(sample) == expected, sample


def test_empty_sample_defaults_to_english():
    assert extract.detect_language("") == "en"


def test_split_text_keeps_short_text_whole():
    text = "One short sentence."
    assert tts_convert.split_text(text, max_chars=100) == [text]


def test_split_text_respects_the_limit_at_sentence_boundaries():
    sentence = "This sentence is repeated to build a long paragraph. "
    text = sentence * 40
    chunks = tts_convert.split_text(text, max_chars=200)

    assert len(chunks) > 1
    assert all(chunk for chunk in chunks)
    assert all(len(chunk) <= 200 for chunk in chunks)
    assert all(chunk.endswith(".") for chunk in chunks)
    assert " ".join(chunks) == text.strip()


def test_split_text_keeps_an_oversized_sentence_in_one_chunk():
    sentence = "word " * 100
    chunks = tts_convert.split_text(sentence.strip() + ".", max_chars=50)

    assert chunks == [sentence.strip() + "."]
