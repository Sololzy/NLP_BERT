"""
Text Summarization Service using DistilBART.

Uses a BERT-based summarization model to generate concise summaries
of academic texts. This is the 3rd BERT application in the project
(after QA and Plagiarism Detection).

Model: sshleifer/distilbart-cnn-12-6
- Distilled version of BART fine-tuned on CNN/DailyMail
- Good balance of speed and quality for English text
- Handles academic paragraphs well
"""
import logging
from typing import Optional

from app.config import SUMMARIZE_MODEL_NAME
from app.utils.text_preprocess import clean_text

logger = logging.getLogger(__name__)

# ── Global singleton ────────────────────────────────────
_summarize_pipeline = None


def _load_pipeline():
    """Lazy-load the summarization pipeline."""
    global _summarize_pipeline
    if _summarize_pipeline is None:
        logger.info("Loading summarization model: %s …", SUMMARIZE_MODEL_NAME)
        try:
            from transformers import pipeline
            _summarize_pipeline = pipeline(
                "summarization",
                model=SUMMARIZE_MODEL_NAME,
                device=-1,
            )
            logger.info("Summarization model loaded successfully.")
        except Exception as e:
            logger.error("Failed to load summarization model: %s. Using fallback.", str(e))
            _summarize_pipeline = {"mode": "fallback"}
    return _summarize_pipeline


def _fallback_summarize(text: str, max_sentences: int = 3) -> str:
    """
    Extractive summarization fallback using sentence scoring.
    Scores sentences by word frequency (basic TF approach).
    """
    import re
    from collections import Counter

    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    if len(sentences) <= max_sentences:
        return text

    # Count word frequencies
    words = re.findall(r'\b\w+\b', text.lower())
    word_freq = Counter(words)

    # Score each sentence by sum of word frequencies
    scores = []
    for sent in sentences:
        sent_words = re.findall(r'\b\w+\b', sent.lower())
        score = sum(word_freq.get(w, 0) for w in sent_words)
        scores.append(score)

    # Pick top sentences (maintaining original order)
    top_indices = sorted(
        sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:max_sentences]
    )
    return " ".join(sentences[i] for i in top_indices)


def summarize_text(
    text: str,
    max_length: int = 150,
    min_length: int = 40,
) -> dict:
    """
    Generate a summary of the given text.

    Parameters
    ----------
    text       : Input text to summarize
    max_length : Maximum length of summary in tokens
    min_length : Minimum length of summary in tokens

    Returns
    -------
    dict with keys: summary, compression_ratio, word_count_original,
                    word_count_summary, model_used
    """
    pipe = _load_pipeline()

    # Preprocess
    cleaned = clean_text(text)
    word_count_original = len(cleaned.split())

    if word_count_original < 30:
        return {
            "summary": cleaned,
            "compression_ratio": 1.0,
            "word_count_original": word_count_original,
            "word_count_summary": word_count_original,
            "model_used": "passthrough (text too short)",
        }

    # Clamp max_length to reasonable bounds
    max_length = min(max_length, max(50, word_count_original // 3))
    min_length = min(min_length, max_length - 10)

    # DistilBART has a 1024 token limit; truncate if needed
    max_input_chars = 3000
    input_text = cleaned[:max_input_chars]

    # Fallback mode
    if isinstance(pipe, dict) and pipe.get("mode") == "fallback":
        summary = _fallback_summarize(cleaned)
        word_count_summary = len(summary.split())
        compression = round(word_count_summary / max(1, word_count_original), 3)
        return {
            "summary": summary,
            "compression_ratio": compression,
            "word_count_original": word_count_original,
            "word_count_summary": word_count_summary,
            "model_used": "extractive (fallback)",
        }

    try:
        result = pipe(
            input_text,
            max_length=max_length,
            min_length=min_length,
            do_sample=False,
            truncation=True,
        )
        summary = result[0]["summary_text"].strip()
        word_count_summary = len(summary.split())
        compression = round(word_count_summary / max(1, word_count_original), 3)

        return {
            "summary": summary,
            "compression_ratio": compression,
            "word_count_original": word_count_original,
            "word_count_summary": word_count_summary,
            "model_used": SUMMARIZE_MODEL_NAME,
        }
    except Exception as e:
        logger.error("Summarization failed: %s. Using fallback.", str(e))
        summary = _fallback_summarize(cleaned)
        word_count_summary = len(summary.split())
        compression = round(word_count_summary / max(1, word_count_original), 3)
        return {
            "summary": summary,
            "compression_ratio": compression,
            "word_count_original": word_count_original,
            "word_count_summary": word_count_summary,
            "model_used": "extractive (fallback)",
        }
