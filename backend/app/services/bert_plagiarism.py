"""
BERT Plagiarism Detection Service.

Uses Sentence-BERT (SBERT) to compute semantic similarity between sentences.
Instead of simple keyword matching, this captures *meaning* — detecting
paraphrased plagiarism that traditional tools miss.
"""
import logging
import re
from typing import List, Dict

from app.config import SBERT_MODEL_NAME, PLAGIARISM_THRESHOLD

logger = logging.getLogger(__name__)

# ── Global singleton ────────────────────────────────────
_sbert_model = None


def _load_model():
    """Lazy-load the Sentence-BERT model."""
    global _sbert_model
    if _sbert_model is None:
        logger.info("Loading SBERT model: %s …", SBERT_MODEL_NAME)
        from sentence_transformers import SentenceTransformer
        _sbert_model = SentenceTransformer(SBERT_MODEL_NAME)
        logger.info("SBERT model loaded successfully.")
    return _sbert_model


def _split_sentences(text: str) -> List[str]:
    """
    Simple sentence splitter that handles common abbreviations.
    Falls back to regex if nltk is unavailable.
    """
    try:
        import nltk
        try:
            return nltk.sent_tokenize(text)
        except LookupError:
            nltk.download("punkt_tab", quiet=True)
            return nltk.sent_tokenize(text)
    except Exception:
        # Regex fallback
        sentences = re.split(r'(?<=[.!?])\s+', text.strip())
        return [s.strip() for s in sentences if s.strip()]


def check_plagiarism(
    text_source: str,
    text_target: str,
    threshold: float = PLAGIARISM_THRESHOLD,
) -> dict:
    """
    Compare *text_target* against *text_source* for semantic plagiarism.

    Parameters
    ----------
    text_source : str
        The original / reference text.
    text_target : str
        The text to check.
    threshold : float
        Cosine similarity above which a pair is flagged.

    Returns
    -------
    dict with overall_similarity, plagiarism_percentage, flagged_pairs, etc.
    """
    from sentence_transformers import util

    model = _load_model()

    sentences_source = _split_sentences(text_source)
    sentences_target = _split_sentences(text_target)

    if not sentences_source or not sentences_target:
        return {
            "overall_similarity": 0.0,
            "plagiarism_percentage": 0.0,
            "flagged_pairs": [],
            "total_sentences_source": len(sentences_source),
            "total_sentences_target": len(sentences_target),
            "threshold_used": threshold,
        }

    # Encode all sentences
    embeddings_source = model.encode(sentences_source, convert_to_tensor=True)
    embeddings_target = model.encode(sentences_target, convert_to_tensor=True)

    # Cosine similarity matrix  (target × source)
    sim_matrix = util.cos_sim(embeddings_target, embeddings_source)

    flagged_pairs: List[Dict] = []
    flagged_target_indices = set()

    for i in range(len(sentences_target)):
        max_sim = sim_matrix[i].max().item()
        if max_sim >= threshold:
            j = sim_matrix[i].argmax().item()
            flagged_pairs.append({
                "sentence_source": sentences_source[j],
                "sentence_target": sentences_target[i],
                "similarity": round(max_sim, 4),
                "source_index": int(j),
                "target_index": int(i),
            })
            flagged_target_indices.add(i)

    plagiarism_pct = (len(flagged_target_indices) / len(sentences_target)) * 100 if sentences_target else 0.0

    # Overall similarity = average of max similarities for each target sentence
    avg_sim = sum(sim_matrix[i].max().item() for i in range(len(sentences_target))) / len(sentences_target)

    return {
        "overall_similarity": round(avg_sim, 4),
        "plagiarism_percentage": round(plagiarism_pct, 2),
        "flagged_pairs": sorted(flagged_pairs, key=lambda x: x["similarity"], reverse=True),
        "total_sentences_source": len(sentences_source),
        "total_sentences_target": len(sentences_target),
        "threshold_used": threshold,
    }
