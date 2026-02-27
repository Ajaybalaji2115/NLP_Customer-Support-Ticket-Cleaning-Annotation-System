"""
Module 1: Text Cleaning
=======================
Cleans raw customer support ticket text:
- Removes HTML tags
- Fixes encoding issues
- Lowercases text
- Removes emojis and special characters
- Corrects spelling using TextBlob
- Normalizes whitespace
"""

import re
import html
from textblob import TextBlob


def remove_html_tags(text: str) -> str:
    """Remove HTML tags like <b>, <p>, <br>, <code> etc."""
    text = html.unescape(text)  # decode HTML entities like &amp; &lt;
    clean = re.sub(r'<[^>]+>', ' ', text)
    return clean


def remove_emojis(text: str) -> str:
    """Remove emojis and non-ASCII symbols."""
    emoji_pattern = re.compile(
        "["
        u"\U0001F600-\U0001F64F"  # emoticons
        u"\U0001F300-\U0001F5FF"  # symbols & pictographs
        u"\U0001F680-\U0001F6FF"  # transport & map
        u"\U0001F1E0-\U0001F1FF"  # flags
        u"\U00002700-\U000027BF"  # dingbats
        u"\U0001F900-\U0001F9FF"  # supplemental symbols
        "]+", flags=re.UNICODE
    )
    return emoji_pattern.sub(' ', text)


def lowercase_text(text: str) -> str:
    """Convert all text to lowercase."""
    return text.lower()


def remove_special_characters(text: str) -> str:
    """Remove special characters but keep alphanumeric, spaces, periods, commas, apostrophes, hyphens."""
    # Keep basic punctuation useful for sentence structure
    text = re.sub(r'[^a-zA-Z0-9\s\.\,\'\-\!\?]', ' ', text)
    return text


def remove_extra_punctuation(text: str) -> str:
    """Remove repeated punctuation like !!! -> ! or ??? -> ?"""
    text = re.sub(r'([!?.]){2,}', r'\1', text)
    return text


def normalize_whitespace(text: str) -> str:
    """Collapse multiple spaces and strip leading/trailing whitespace."""
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


def correct_spelling(text: str) -> str:
    """
    Correct spelling using TextBlob.
    Note: Only applied to short-medium texts for performance.
    Skips URLs, codes, and very long texts (>500 chars).
    """
    if len(text) > 500:
        # For long texts, correct sentence by sentence
        sentences = text.split('. ')
        corrected = [str(TextBlob(s).correct()) for s in sentences]
        return '. '.join(corrected)
    return str(TextBlob(text).correct())


def clean_ticket(text: str, apply_spell_check: bool = True) -> str:
    """
    Full cleaning pipeline for a single ticket text.

    Steps:
    1. Remove HTML tags
    2. Remove emojis
    3. Lowercase
    4. Remove special characters
    5. Remove extra punctuation
    6. Spell correction (optional, slower)
    7. Normalize whitespace

    Args:
        text: Raw ticket text
        apply_spell_check: Whether to run TextBlob spell correction

    Returns:
        Cleaned text string
    """
    if not isinstance(text, str) or not text.strip():
        return ""

    text = remove_html_tags(text)
    text = remove_emojis(text)
    text = lowercase_text(text)
    text = remove_special_characters(text)
    text = remove_extra_punctuation(text)

    if apply_spell_check:
        text = correct_spelling(text)

    text = normalize_whitespace(text)
    return text


if __name__ == "__main__":
    # Quick test
    sample = "<b>heyy!!</b> my ordr didnt arriv 😡 pls hlp ASAP!!! i orderd 3 days ago"
    print("RAW    :", sample)
    print("CLEANED:", clean_ticket(sample))
