"""
Module 2: NLP Preprocessing
============================
Applies NLP preprocessing steps to cleaned text:
- Sentence tokenization
- Word tokenization
- Stop-word removal
- POS tagging
- Lemmatization (using spaCy)
"""

import nltk
import spacy
from nltk.tokenize import word_tokenize, sent_tokenize
from nltk.corpus import stopwords
from nltk import pos_tag

# Download required NLTK data (safe to run multiple times)
def download_nltk_resources():
    resources = [
        ('tokenizers/punkt', 'punkt'),
        ('tokenizers/punkt_tab', 'punkt_tab'),
        ('corpora/stopwords', 'stopwords'),
        ('taggers/averaged_perceptron_tagger', 'averaged_perceptron_tagger'),
        ('taggers/averaged_perceptron_tagger_eng', 'averaged_perceptron_tagger_eng'),
        ('corpora/wordnet', 'wordnet'),
    ]
    for path, name in resources:
        try:
            nltk.data.find(path)
        except LookupError:
            nltk.download(name, quiet=True)


download_nltk_resources()

# Load spaCy model (once at module level for efficiency)
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    raise OSError(
        "spaCy model 'en_core_web_sm' not found.\n"
        "Run: python -m spacy download en_core_web_sm"
    )

STOP_WORDS = set(stopwords.words('english'))


def sentence_tokenize(text: str) -> list:
    """Split text into sentences."""
    if not text:
        return []
    return sent_tokenize(text)


def word_tokenize_text(text: str) -> list:
    """Split text into word tokens."""
    if not text:
        return []
    return word_tokenize(text)


def remove_stopwords(tokens: list) -> list:
    """
    Remove English stop words from token list.
    Keeps words that carry meaning (nouns, verbs, adjectives).
    """
    return [t for t in tokens if t.lower() not in STOP_WORDS and t.isalpha()]


def pos_tag_tokens(tokens: list) -> list:
    """
    Apply Part-of-Speech tagging to tokens.
    Returns list of (word, POS_tag) tuples.
    e.g. [('account', 'NN'), ('login', 'VB'), ...]
    """
    return pos_tag(tokens)


def lemmatize_text(text: str) -> list:
    """
    Lemmatize text using spaCy.
    Returns a list of lemmas for content words (not stop words, not punct).
    e.g. "orders" -> "order", "running" -> "run"
    """
    if not text:
        return []
    doc = nlp(text)
    lemmas = [
        token.lemma_.lower()
        for token in doc
        if not token.is_stop
        and not token.is_punct
        and not token.is_space
        and token.is_alpha
        and len(token.lemma_) > 1
    ]
    return lemmas


def preprocess(text: str) -> dict:
    """
    Full preprocessing pipeline for a single cleaned text.

    Args:
        text: Cleaned ticket text

    Returns:
        dict with keys:
            - sentences: list of sentences
            - tokens: all word tokens
            - tokens_no_stop: tokens with stopwords removed
            - pos_tags: list of (word, tag) tuples
            - lemmas: list of lemmatized content words
    """
    if not text:
        return {
            "sentences": [],
            "tokens": [],
            "tokens_no_stop": [],
            "pos_tags": [],
            "lemmas": []
        }

    sentences = sentence_tokenize(text)
    tokens = word_tokenize_text(text)
    tokens_no_stop = remove_stopwords(tokens)
    pos_tags = pos_tag_tokens(tokens_no_stop)
    lemmas = lemmatize_text(text)

    return {
        "sentences": sentences,
        "tokens": tokens,
        "tokens_no_stop": tokens_no_stop,
        "pos_tags": pos_tags,
        "lemmas": lemmas
    }


if __name__ == "__main__":
    sample = "my account has been suspended without any reason i need it fixed immediately"
    result = preprocess(sample)
    print("Sentences   :", result["sentences"])
    print("Tokens      :", result["tokens"])
    print("No Stopwords:", result["tokens_no_stop"])
    print("POS Tags    :", result["pos_tags"])
    print("Lemmas      :", result["lemmas"])
