"""
BERT Plagiarism Detection Service.

Uses Sentence-BERT (SBERT) to compute semantic similarity between sentences.
Instead of simple keyword matching, this captures *meaning* — detecting
paraphrased plagiarism that traditional tools miss.

Improvements:
- Text preprocessing pipeline (clean_text, normalize unicode)
- Cross-submission checking support
"""
import logging
import re
from typing import List, Dict

from app.config import SBERT_MODEL_NAME, PLAGIARISM_THRESHOLD
from app.utils.text_preprocess import clean_text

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
    text_source : The original / reference text.
    text_target : The text to check.
    threshold   : Cosine similarity above which a pair is flagged.

    Returns
    -------
    dict with overall_similarity, plagiarism_percentage, flagged_pairs, etc.
    """
    from sentence_transformers import util

    model = _load_model()

    # Preprocess both texts before comparison
    text_source = clean_text(text_source)
    text_target = clean_text(text_target)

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
    avg_sim = sum(sim_matrix[i].max().item() for i in range(len(sentences_target))) / len(sentences_target)

    return {
        "overall_similarity": round(avg_sim, 4),
        "plagiarism_percentage": round(plagiarism_pct, 2),
        "flagged_pairs": sorted(flagged_pairs, key=lambda x: x["similarity"], reverse=True),
        "total_sentences_source": len(sentences_source),
        "total_sentences_target": len(sentences_target),
        "threshold_used": threshold,
    }


def cross_check_submissions(
    new_content: str,
    existing_submissions: List[Dict],
    threshold: float = 0.70,
    top_n: int = 5,
) -> List[Dict]:
    """
    Compare new submission content against all existing submissions.

    Parameters
    ----------
    new_content          : Text of the new submission
    existing_submissions : List of dicts with keys: id, title, content, student_name
    threshold            : Similarity threshold for flagging
    top_n                : Return top N most similar submissions

    Returns
    -------
    List of dicts with: submission_id, title, student_name, similarity_score, is_flagged
    """
    if not existing_submissions:
        return []

    model = _load_model()

    # Preprocess new content
    new_content_clean = clean_text(new_content)

    # Encode new content (use full text embedding for document-level comparison)
    try:
        new_embedding = model.encode(new_content_clean[:3000], convert_to_tensor=True)
    except Exception as e:
        logger.error("Failed to encode new submission: %s", e)
        return []

    results = []
    for sub in existing_submissions:
        try:
            existing_clean = clean_text(sub.get("content", ""))[:3000]
            existing_embedding = model.encode(existing_clean, convert_to_tensor=True)

            from sentence_transformers import util
            sim_score = float(util.cos_sim(new_embedding, existing_embedding)[0][0])

            results.append({
                "submission_id": sub["id"],
                "title": sub["title"],
                "student_name": sub.get("student_name", "Unknown"),
                "similarity_score": round(sim_score, 4),
                "is_flagged": sim_score >= threshold,
            })
        except Exception as e:
            logger.warning("Error comparing with submission %s: %s", sub.get("id"), e)
            continue

    # Sort by similarity descending and return top N
    results.sort(key=lambda x: x["similarity_score"], reverse=True)
    return results[:top_n]
