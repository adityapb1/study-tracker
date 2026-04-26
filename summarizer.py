# ============================================================
#  summarizer.py  –  AI Notes Summarizer Module
#  Used by main.py (Smart Study Planner)
#
#  Features:
#    • extract_text_from_pdf(file)   → raw text from PDF
#    • summarize_text(text, n)       → extractive summary (top sentences)
#    • extract_key_points(text, n)   → important keyword-driven points
#    • get_readability_stats(text)   → word/sentence/reading-time stats
#    • get_topic_keywords(text, n)   → top keywords with scores
# ============================================================

import re
import math
import string
from collections import Counter, defaultdict
from io import BytesIO

import PyPDF2


# ─────────────────────────────────────────────
#  ENGLISH STOP-WORDS  (built-in, no NLTK needed)
# ─────────────────────────────────────────────
STOP_WORDS = {
    "a", "an", "the", "and", "or", "but", "in", "on", "at", "to", "for",
    "of", "with", "by", "from", "is", "are", "was", "were", "be", "been",
    "being", "have", "has", "had", "do", "does", "did", "will", "would",
    "could", "should", "may", "might", "shall", "can", "need", "dare",
    "ought", "used", "this", "that", "these", "those", "i", "you", "he",
    "she", "it", "we", "they", "me", "him", "her", "us", "them", "my",
    "your", "his", "its", "our", "their", "what", "which", "who", "whom",
    "when", "where", "why", "how", "all", "each", "every", "both", "few",
    "more", "most", "other", "some", "such", "no", "not", "only", "own",
    "same", "so", "than", "too", "very", "just", "because", "as", "until",
    "while", "although", "though", "if", "then", "up", "out", "about",
    "into", "through", "during", "before", "after", "above", "below",
    "between", "among", "also", "any", "its", "there", "their", "s",
    "t", "re", "ve", "ll", "d", "m", "didn", "don", "doesn", "isn",
    "aren", "wasn", "weren", "hasn", "haven", "won", "wouldn", "couldn",
    "shouldn", "here", "over", "again", "further", "once",
}


# ─────────────────────────────────────────────
#  INTERNAL HELPERS
# ─────────────────────────────────────────────

def _clean_text(text: str) -> str:
    """
    Remove excessive whitespace, fix common PDF artefacts
    (hyphen line-breaks, ligatures, page-number lines).
    """
    # Remove lines that are just numbers (PDF page numbers)
    text = re.sub(r'^\s*\d+\s*$', '', text, flags=re.MULTILINE)
    # Fix hyphenated line breaks (e.g. "impor-\ntant" → "important")
    text = re.sub(r'-\n(\w)', r'\1', text)
    # Collapse multiple newlines
    text = re.sub(r'\n{2,}', '\n\n', text)
    # Collapse excessive spaces
    text = re.sub(r'[ \t]{2,}', ' ', text)
    # Strip leading/trailing
    return text.strip()


def _split_sentences(text: str) -> list[str]:
    """
    Split text into sentences using regex.
    Handles abbreviations like 'e.g.', 'i.e.', 'Dr.', 'Mr.' etc.
    """
    # Mark common abbreviations so they don't split
    abbrevs = ["Mr", "Mrs", "Dr", "Prof", "Sr", "Jr", "e.g", "i.e",
                "etc", "vs", "St", "Fig", "No", "pp", "ch"]
    protected = text
    for ab in abbrevs:
        protected = protected.replace(f"{ab}.", f"{ab}<DOT>")

    # Split on sentence-ending punctuation followed by whitespace + capital
    parts = re.split(r'(?<=[.!?])\s+(?=[A-Z\"\'])', protected)

    sentences = []
    for part in parts:
        # Restore abbreviation dots
        part = part.replace("<DOT>", ".")
        part = part.strip()
        if len(part.split()) >= 4:   # Skip tiny fragments
            sentences.append(part)
    return sentences


def _tokenize_words(text: str) -> list[str]:
    """
    Lowercase, strip punctuation, return non-stop words.
    """
    tokens = re.findall(r'\b[a-zA-Z]{2,}\b', text.lower())
    return [t for t in tokens if t not in STOP_WORDS]


def _word_frequency(words: list[str]) -> dict[str, float]:
    """
    Compute normalised word frequency (TF-style).
    Divides each count by the maximum count so scores are in [0, 1].
    """
    freq = Counter(words)
    if not freq:
        return {}
    max_count = max(freq.values())
    return {word: count / max_count for word, count in freq.items()}


def _sentence_scores(sentences: list[str], freq: dict[str, float]) -> dict[int, float]:
    """
    Score each sentence by summing the normalised frequencies of its words.
    Penalise very long sentences slightly so summaries stay readable.
    """
    scores: dict[int, float] = {}
    for idx, sent in enumerate(sentences):
        words = _tokenize_words(sent)
        if not words:
            continue
        raw_score = sum(freq.get(w, 0) for w in words)
        # Normalise by sentence length to avoid bias toward long sentences
        length_penalty = math.log(len(words) + 1)
        scores[idx] = raw_score / length_penalty
    return scores


# ─────────────────────────────────────────────
#  PUBLIC API
# ─────────────────────────────────────────────

def extract_text_from_pdf(file) -> str:
    """
    Extract all text from an uploaded PDF file object.

    Parameters
    ----------
    file : file-like object  (e.g. Streamlit UploadedFile)

    Returns
    -------
    str  – extracted text, cleaned up.
    """
    try:
        reader = PyPDF2.PdfReader(BytesIO(file.read()))
        pages_text = []
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                pages_text.append(page_text)
        raw = "\n\n".join(pages_text)
        return _clean_text(raw)
    except Exception as exc:
        return f"[PDF extraction error: {exc}]"


def summarize_text(text: str, num_sentences: int = 5) -> str:
    """
    Extractive summarisation using sentence-frequency scoring.

    Algorithm
    ---------
    1. Split text into sentences.
    2. Compute normalised word frequency (stop-words excluded).
    3. Score each sentence by the sum of its word-frequency scores,
       normalised by log(sentence_length) to balance length.
    4. Return the top-N sentences in **original document order**.

    Parameters
    ----------
    text          : input text
    num_sentences : number of sentences in the summary (default 5)

    Returns
    -------
    str – summary paragraph
    """
    text = _clean_text(text)
    sentences = _split_sentences(text)

    if not sentences:
        return "No content could be extracted for summarisation."

    # Cap num_sentences at the total available
    num_sentences = min(num_sentences, len(sentences))

    words = _tokenize_words(text)
    freq  = _word_frequency(words)
    scores = _sentence_scores(sentences, freq)

    # Pick top-N by score, then sort by original index to preserve flow
    top_indices = sorted(
        sorted(scores, key=scores.get, reverse=True)[:num_sentences]
    )

    summary_sentences = [sentences[i] for i in top_indices]
    return " ".join(summary_sentences)


def extract_key_points(text: str, num_points: int = 7) -> list[str]:
    """
    Extract key points as bullet-friendly phrases.

    Strategy
    --------
    • Score sentences (same as summarise_text).
    • Select a wider pool (2× num_points).
    • For each selected sentence, trim it to ≤ 18 words to get a
      concise, bullet-ready snippet.
    • Deduplicate by checking whether the first 6 words repeat.

    Parameters
    ----------
    text       : input text
    num_points : number of key points to return (default 7)

    Returns
    -------
    list[str] – list of short key-point strings
    """
    text = _clean_text(text)
    sentences = _split_sentences(text)

    if not sentences:
        return ["No key points could be identified."]

    num_points = min(num_points, len(sentences))

    words = _tokenize_words(text)
    freq  = _word_frequency(words)
    scores = _sentence_scores(sentences, freq)

    # Grab a larger pool so we have room to deduplicate
    pool_size  = min(num_points * 2, len(sentences))
    top_indices = sorted(scores, key=scores.get, reverse=True)[:pool_size]

    seen_starts: set[str] = set()
    key_points: list[str] = []

    for idx in top_indices:
        sent  = sentences[idx].strip()
        # Trim to ≤ 20 words for a punchy bullet
        words_in_sent = sent.split()
        trimmed = " ".join(words_in_sent[:20])
        if len(words_in_sent) > 20:
            trimmed += "…"

        # Dedup check: first 5 words must be unique
        start_key = " ".join(words_in_sent[:5]).lower()
        if start_key not in seen_starts:
            seen_starts.add(start_key)
            key_points.append(trimmed)

        if len(key_points) >= num_points:
            break

    return key_points if key_points else ["No key points found."]


def get_topic_keywords(text: str, num_keywords: int = 10) -> list[tuple[str, float]]:
    """
    Return the top N content keywords with their normalised frequency score.

    Parameters
    ----------
    text         : input text
    num_keywords : how many keywords to return (default 10)

    Returns
    -------
    list of (keyword, score) tuples, sorted by score descending
    """
    words = _tokenize_words(_clean_text(text))
    freq  = _word_frequency(words)
    # Sort by score and return top-N
    sorted_kws = sorted(freq.items(), key=lambda x: x[1], reverse=True)
    return sorted_kws[:num_keywords]


def get_readability_stats(text: str) -> dict:
    """
    Return basic readability / content statistics.

    Returns
    -------
    dict with keys:
        word_count, sentence_count, unique_words,
        avg_sentence_length, reading_time_minutes
    """
    text = _clean_text(text)
    sentences   = _split_sentences(text)
    all_words   = re.findall(r'\b[a-zA-Z]+\b', text)
    unique_set  = set(w.lower() for w in all_words)

    word_count      = len(all_words)
    sentence_count  = len(sentences)
    unique_words    = len(unique_set)
    avg_sent_len    = round(word_count / sentence_count, 1) if sentence_count else 0
    # Average adult reading speed ≈ 200–250 wpm
    reading_time    = round(word_count / 225, 1)

    return {
        "word_count":           word_count,
        "sentence_count":       sentence_count,
        "unique_words":         unique_words,
        "avg_sentence_length":  avg_sent_len,
        "reading_time_minutes": reading_time,
    }
