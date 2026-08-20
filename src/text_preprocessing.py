"""
Text Preprocessing & NLP Utilities
Handles text cleaning, tokenization, lemmatization, and resilient NLTK resource management.
"""

import re
import string
import logging
from typing import List, Set, Optional

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Track NLTK download status
_NLTK_INITIALIZED = False
_STOPWORDS: Set[str] = set()
_LEMMATIZER = None


def ensure_nltk_resources():
    """
    Safely download and ensure required NLTK resources are available.
    Designed to be robust in cloud environments like Streamlit Community Cloud.
    """
    global _NLTK_INITIALIZED, _STOPWORDS, _LEMMATIZER
    if _NLTK_INITIALIZED:
        return

    import nltk

    required_packages = [
        ("corpora/stopwords", "stopwords"),
        ("tokenizers/punkt", "punkt"),
        ("tokenizers/punkt_tab", "punkt_tab"),
        ("corpora/wordnet", "wordnet"),
    ]

    for path, package_name in required_packages:
        try:
            nltk.data.find(path)
        except (LookupError, Exception):
            try:
                nltk.download(package_name, quiet=True, raise_on_error=False)
            except Exception as e:
                logger.warning(f"Could not download NLTK package {package_name}: {e}")

    try:
        from nltk.corpus import stopwords
        _STOPWORDS = set(stopwords.words("english"))
    except Exception:
        # Fallback basic English stopwords
        _STOPWORDS = {
            "a", "about", "above", "after", "again", "against", "all", "am", "an", "and",
            "any", "are", "aren't", "as", "at", "be", "because", "been", "before", "being",
            "below", "between", "both", "but", "by", "can't", "cannot", "could", "couldn't",
            "did", "didn't", "do", "does", "doesn't", "doing", "don't", "down", "during",
            "each", "few", "for", "from", "further", "had", "hadn't", "has", "hasn't",
            "have", "haven't", "having", "he", "he'd", "he'll", "he's", "her", "here",
            "here's", "hers", "herself", "him", "himself", "his", "how", "how's", "i",
            "i'd", "i'll", "i'm", "i've", "if", "in", "into", "is", "isn't", "it", "it's",
            "its", "itself", "let's", "me", "more", "most", "mustn't", "my", "myself",
            "no", "nor", "not", "of", "off", "on", "once", "only", "or", "other", "ought",
            "our", "ours", "ourselves", "out", "over", "own", "same", "shan't", "she",
            "she'd", "she'll", "she's", "should", "shouldn't", "so", "some", "such",
            "than", "that", "that's", "the", "their", "theirs", "them", "themselves",
            "then", "there", "there's", "these", "they", "they'd", "they'll", "they're",
            "they've", "this", "those", "through", "to", "too", "under", "until", "up",
            "very", "was", "wasn't", "we", "we'd", "we'll", "we're", "we've", "were",
            "weren't", "what", "what's", "when", "when's", "where", "where's", "which",
            "while", "who", "who's", "whom", "why", "why's", "with", "won't", "would",
            "wouldn't", "you", "you'd", "you'll", "you're", "you've", "your", "yours",
            "yourself", "yourselves"
        }

    # Ensure technical terms aren't accidentally treated as stopwords
    tech_preservations = {"c", "r", "go", "it", "ai", "ml", "os", "ip", "ui", "ux", "qa"}
    _STOPWORDS = _STOPWORDS - tech_preservations

    try:
        from nltk.stem import WordNetLemmatizer
        _LEMMATIZER = WordNetLemmatizer()
    except Exception:
        _LEMMATIZER = None

    _NLTK_INITIALIZED = True


# Initialize on import safely
ensure_nltk_resources()


def clean_text(
    text: str,
    remove_urls: bool = True,
    remove_emails: bool = True,
    remove_special_chars: bool = True,
    lowercase: bool = True
) -> str:
    """
    Clean and sanitize raw text extracted from documents or input forms.

    Args:
        text: Raw input string.
        remove_urls: Whether to strip web URLs.
        remove_emails: Whether to strip email addresses.
        remove_special_chars: Whether to replace non-alphanumeric punctuation with spaces.
        lowercase: Whether to convert text to lowercase.

    Returns:
        Cleaned text string.
    """
    if not text or not isinstance(text, str):
        return ""

    cleaned = text

    # Standardize unicode characters / bullet points
    bullet_chars = r"[\u2022\u2023\u25E6\u2043\u2219\u25AA\u25AB\u25CF\u25CB\u25A0\u25A1\u25B6\u27A2\u2713\u2714\u2013\u2014]"
    cleaned = re.sub(bullet_chars, " ", cleaned)

    # Normalize line breaks and tabs
    cleaned = re.sub(r"[\r\n\t]+", " ", cleaned)

    if remove_urls:
        cleaned = re.sub(r"https?://\S+|www\.\S+", " ", cleaned)

    if remove_emails:
        cleaned = re.sub(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b", " ", cleaned)

    # Normalize phone numbers
    cleaned = re.sub(r"\+?\d[\d -]{8,14}\d", " ", cleaned)

    if lowercase:
        cleaned = cleaned.lower()

    if remove_special_chars:
        # Preserve specific characters common in programming languages: C++, C#, .NET, Node.js
        # We replace other punctuation with whitespace
        cleaned = re.sub(r"[^a-zA-Z0-9\+\#\.\/\-\s]", " ", cleaned)

    # Collapse multiple spaces
    cleaned = re.sub(r"\s+", " ", cleaned).strip()

    return cleaned


def tokenize(text: str) -> List[str]:
    """
    Tokenize text into a list of word tokens.
    Uses NLTK word_tokenize with resilient fallback to regex.
    """
    ensure_nltk_resources()
    if not text:
        return []

    try:
        from nltk.tokenize import word_tokenize
        tokens = word_tokenize(text)
    except Exception:
        # Fallback regex tokenization preserving technical symbols like C++, C#, Node.js
        tokens = re.findall(r"[A-Za-z0-9\+\#\.\-]+", text)

    return tokens


def lemmatize_word(word: str) -> str:
    """
    Lemmatize a single word token.
    """
    ensure_nltk_resources()
    if _LEMMATIZER:
        try:
            return _LEMMATIZER.lemmatize(word)
        except Exception:
            return word
    return word


def remove_stopwords(tokens: List[str]) -> List[str]:
    """
    Remove stopwords from a list of tokens while keeping programming/tech keywords.
    """
    ensure_nltk_resources()
    return [token for token in tokens if token.lower() not in _STOPWORDS and len(token) > 0]


def preprocess_text(text: str, lemmatize: bool = True) -> str:
    """
    Full end-to-end preprocessing pipeline for vectorization and similarity comparison.
    1. Cleans text
    2. Tokenizes
    3. Removes stopwords
    4. Lemmatizes (optional)
    5. Re-assembles normalized string
    """
    if not text:
        return ""

    cleaned = clean_text(text, lowercase=True)
    tokens = tokenize(cleaned)
    filtered = remove_stopwords(tokens)

    if lemmatize and _LEMMATIZER:
        processed_tokens = [lemmatize_word(t) for t in filtered]
    else:
        processed_tokens = filtered

    return " ".join(processed_tokens)


def extract_ngrams(tokens: List[str], n: int = 2) -> List[str]:
    """
    Generate n-grams from a list of tokens.
    """
    if len(tokens) < n:
        return []
    return [" ".join(tokens[i:i + n]) for i in range(len(tokens) - n + 1)]


def get_all_ngrams(text: str, max_n: int = 3) -> List[str]:
    """
    Generate unigrams, bigrams, and trigrams from normalized text.
    """
    cleaned = clean_text(text, lowercase=True)
    tokens = tokenize(cleaned)
    ngrams = list(tokens)  # Unigrams

    for n in range(2, max_n + 1):
        ngrams.extend(extract_ngrams(tokens, n))

    return ngrams
