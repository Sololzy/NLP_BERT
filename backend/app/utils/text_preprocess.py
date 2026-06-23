"""
Text preprocessing utilities for BERT input.

Cleans and normalizes raw text before feeding to BERT-based models,
significantly improving model accuracy and consistency.
"""
import re
import unicodedata
from typing import Optional


def clean_text(text: str) -> str:
    """
    Full cleaning pipeline:
    1. Strip HTML/XML tags
    2. Normalize unicode (NFC)
    3. Fix broken encodings (common in PDF/docx)
    4. Normalize whitespace (tabs → space, multi-space → single space)
    5. Remove zero-width / invisible characters
    6. Strip leading/trailing whitespace
    """
    if not text:
        return ""

    # 1. Remove HTML/XML tags
    text = re.sub(r"<[^>]+>", " ", text)

    # 2. Normalize unicode to NFC (important for Vietnamese)
    text = unicodedata.normalize("NFC", text)

    # 3. Replace common broken-encoding artifacts
    text = text.replace("\x00", "")
    text = text.replace("\ufeff", "")  # BOM
    text = text.replace("\u200b", "")  # Zero-width space
    text = text.replace("\u200c", "")  # Zero-width non-joiner
    text = text.replace("\u200d", "")  # Zero-width joiner
    text = text.replace("\u00a0", " ")  # Non-breaking space
    text = text.replace("\u2019", "'")  # Right single quote
    text = text.replace("\u2018", "'")  # Left single quote
    text = text.replace("\u201c", '"')  # Left double quote
    text = text.replace("\u201d", '"')  # Right double quote

    # 4. Normalize line endings
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # 5. Replace tabs with spaces
    text = text.replace("\t", " ")

    # 6. Collapse multiple spaces (but preserve single newlines for sentence splitting)
    text = re.sub(r" {2,}", " ", text)

    # 7. Collapse multiple newlines
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def normalize_for_bert(text: str) -> str:
    """
    Normalize text for BERT input:
    - Apply clean_text()
    - Collapse newlines to spaces (BERT doesn't use line structure)
    - Final whitespace normalization
    """
    text = clean_text(text)
    # For BERT, convert newlines to spaces since it processes continuous text
    text = text.replace("\n", " ")
    text = re.sub(r" {2,}", " ", text)
    return text.strip()


def truncate_for_bert(text: str, max_chars: int = 1800, overlap: int = 200):
    """
    Split long text into overlapping chunks for BERT's 512-token limit.

    Parameters
    ----------
    text      : The input text (already cleaned)
    max_chars : Maximum characters per chunk (~1800 chars ≈ ~400 tokens)
    overlap   : Overlap between consecutive chunks (for context continuity)

    Returns
    -------
    List of text chunks
    """
    if len(text) <= max_chars:
        return [text]

    chunks = []
    start = 0
    while start < len(text):
        end = min(start + max_chars, len(text))
        # Try to split at a sentence boundary (period, !, ?)
        if end < len(text):
            # Look for last sentence end within the chunk
            split_point = max(
                text.rfind(". ", start, end),
                text.rfind("! ", start, end),
                text.rfind("? ", start, end),
                text.rfind("\n", start, end),
            )
            if split_point > start + overlap:
                end = split_point + 1  # Include the punctuation

        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break
        start = end - overlap  # Overlap for context continuity

    return chunks


def interpret_confidence(score: float) -> str:
    """
    Map BERT QA confidence score to a Vietnamese human-readable label.

    Parameters
    ----------
    score : float — raw BERT score (0.0 to 1.0)

    Returns
    -------
    str — Vietnamese confidence label
    """
    if score >= 0.85:
        return "Rất chắc chắn"
    elif score >= 0.65:
        return "Khá chắc chắn"
    elif score >= 0.40:
        return "Không chắc chắn lắm"
    elif score >= 0.20:
        return "Ít chắc chắn"
    else:
        return "Câu hỏi nằm ngoài ngữ cảnh"


def extract_sentences(text: str) -> list[str]:
    """
    Split text into sentences, trying NLTK first then falling back to regex.
    """
    try:
        import nltk
        try:
            return nltk.sent_tokenize(text)
        except LookupError:
            nltk.download("punkt_tab", quiet=True)
            return nltk.sent_tokenize(text)
    except Exception:
        sentences = re.split(r'(?<=[.!?])\s+', text.strip())
        return [s.strip() for s in sentences if s.strip()]
