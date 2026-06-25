"""
BERT Question Answering Service.

Uses a pre-trained BERT model fine-tuned on SQuAD 2.0 to extract answers
from context documents. The model is loaded once (singleton) when the
application starts, so subsequent requests are fast.

Improvements:
- Text preprocessing pipeline (clean_text)
- Semantic context retrieval via SBERT (auto-select best context)
- Confidence calibration with Vietnamese labels
- Support for switchable QA model (English / Vietnamese / Multilingual)
- Dynamic context loading from CONTEXT_DIR (includes uploaded documents)
"""
import json
import os
import logging
from typing import Dict, List, Optional

from app.config import QA_MODEL_NAME, QA_MODEL_VI, QA_MODEL_MULTI, SBERT_MODEL_NAME, CONTEXT_DIR
from app.utils.text_preprocess import clean_text, normalize_for_bert, truncate_for_bert, interpret_confidence

logger = logging.getLogger(__name__)

# ── Global singletons ────────────────────────────────────
_qa_pipelines: Dict[str, object] = {}   # model_name → pipeline
_contexts: Dict[str, dict] = {}
_context_embeddings: Optional[object] = None  # SBERT embeddings for auto-select
_sbert_for_qa: Optional[object] = None        # SBERT model for context retrieval

# Available QA models
QA_MODELS = {
    "english": QA_MODEL_NAME,
    "vietnamese": QA_MODEL_VI,
    "multilingual": QA_MODEL_MULTI,
}
DEFAULT_QA_MODEL = "vietnamese"


def _load_pipeline(model_key: str = DEFAULT_QA_MODEL):
    """Lazy-load the BERT QA pipeline for a given model key."""
    global _qa_pipelines
    model_name = QA_MODELS.get(model_key, QA_MODEL_NAME)

    if model_name not in _qa_pipelines:
        logger.info("Loading QA model '%s': %s  (this may take a minute) …", model_key, model_name)
        try:
            from transformers import pipeline
            _qa_pipelines[model_name] = pipeline(
                "question-answering",
                model=model_name,
                device=-1,
                handle_long_generation=False,
            )
            logger.info("QA model '%s' loaded successfully.", model_key)
        except Exception as e:
            logger.error("Failed to load QA pipeline '%s': %s. Using fallback mode.", model_key, str(e))
            _qa_pipelines[model_name] = {"mode": "fallback"}

    return _qa_pipelines[model_name]


def _load_sbert_for_qa():
    """Lazy-load SBERT model for semantic context retrieval."""
    global _sbert_for_qa
    if _sbert_for_qa is None:
        try:
            from sentence_transformers import SentenceTransformer
            _sbert_for_qa = SentenceTransformer(SBERT_MODEL_NAME)
            logger.info("SBERT for context retrieval loaded.")
        except Exception as e:
            logger.warning("Could not load SBERT for context retrieval: %s", e)
    return _sbert_for_qa


def _load_contexts(force_reload: bool = False) -> Dict[str, dict]:
    """Load ALL context documents from CONTEXT_DIR (sample + uploaded)."""
    global _contexts, _context_embeddings
    if _contexts and not force_reload:
        return _contexts

    new_contexts: Dict[str, dict] = {}

    for fname in os.listdir(CONTEXT_DIR):
        if not fname.endswith(".json"):
            continue
        fpath = os.path.join(CONTEXT_DIR, fname)
        try:
            with open(fpath, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, list):
                # sample_contexts.json format
                for item in data:
                    new_contexts[item["id"]] = item
            elif isinstance(data, dict) and "content" in data:
                # Uploaded document format
                new_contexts[data["id"]] = data
        except Exception as e:
            logger.warning("Failed to load context file %s: %s", fname, e)

    _contexts = new_contexts
    _context_embeddings = None  # Reset embeddings so they rebuild
    logger.info("Loaded %d context documents from CONTEXT_DIR.", len(_contexts))
    return _contexts


def reload_contexts():
    """Force-reload contexts (called after a document is uploaded/deleted)."""
    return _load_contexts(force_reload=True)


def _get_context_embeddings():
    """Compute (or retrieve cached) SBERT embeddings for all contexts."""
    global _context_embeddings
    if _context_embeddings is not None:
        return _context_embeddings

    model = _load_sbert_for_qa()
    if model is None:
        return None

    contexts = _load_contexts()
    if not contexts:
        return None

    ctx_ids = list(contexts.keys())
    ctx_texts = [normalize_for_bert(ctx["content"])[:2000] for ctx in contexts.values()]

    try:
        from sentence_transformers import SentenceTransformer
        _context_embeddings = {
            "ids": ctx_ids,
            "embeddings": model.encode(ctx_texts, convert_to_tensor=True),
        }
        logger.info("Computed SBERT embeddings for %d contexts.", len(ctx_ids))
    except Exception as e:
        logger.warning("Failed to compute context embeddings: %s", e)
        return None

    return _context_embeddings


def find_best_context(question: str) -> Optional[str]:
    """
    Use SBERT to find the most semantically relevant context for a question.

    Returns the context_id of the best match, or None if SBERT unavailable.
    """
    model = _load_sbert_for_qa()
    emb_data = _get_context_embeddings()
    if model is None or emb_data is None:
        return None

    try:
        from sentence_transformers import util
        q_embedding = model.encode(normalize_for_bert(question), convert_to_tensor=True)
        cos_scores = util.cos_sim(q_embedding, emb_data["embeddings"])[0]
        best_idx = int(cos_scores.argmax())
        best_id = emb_data["ids"][best_idx]
        best_score = float(cos_scores[best_idx])
        logger.info("Auto-selected context '%s' (score: %.3f) for question: %s",
                    best_id, best_score, question[:60])
        return best_id
    except Exception as e:
        logger.warning("Context auto-selection failed: %s", e)
        return None


# ── Public API ──────────────────────────────────────────

def get_available_contexts() -> List[dict]:
    """Return a list of available context documents (id, title, preview)."""
    contexts = _load_contexts()
    result = [
        {
            "id": ctx["id"],
            "title": ctx["title"],
            "preview": ctx["content"][:150] + "…" if len(ctx["content"]) > 150 else ctx["content"],
        }
        for ctx in contexts.values()
    ]
    # Always include auto-select option at top
    result.insert(0, {
        "id": "auto",
        "title": "🔍 Auto-Select (SBERT Semantic Search)",
        "preview": "Automatically finds the most relevant context for your question using semantic similarity.",
    })
    return result


def _fallback_answer(question: str, context: str) -> dict:
    """
    Fallback answer extraction when BERT is unavailable.
    Finds the sentence most similar to the question using keyword overlap.
    """
    import re

    sentences = re.split(r'(?<=[.!?])\s+', context.strip())
    q_words = set(question.lower().split())
    q_words = {w for w in q_words if len(w) > 3}

    best_sentence = ""
    best_score = 0

    for sent in sentences:
        sent_words = set(sent.lower().split())
        overlap = len(q_words & sent_words)
        if overlap > best_score:
            best_score = overlap
            best_sentence = sent.strip()

    confidence = min(best_score / max(1, len(q_words)), 1.0) if q_words else 0.0

    if best_score == 0 or not best_sentence:
        best_sentence = "Xin lỗi, tôi không tìm thấy câu trả lời phù hợp trong tài liệu ngữ cảnh này."
        confidence = 0.0

    return {"answer": best_sentence[:300], "confidence": round(confidence, 4)}


def answer_question(
    question: str,
    context_id: str = "auto",
    model_key: str = DEFAULT_QA_MODEL,
) -> dict:
    """
    Answer a question given a context document ID.

    Parameters
    ----------
    question   : The question to answer
    context_id : Context document ID, or "auto" for SBERT semantic search
    model_key  : One of "english", "vietnamese", "multilingual"

    Returns
    -------
    dict with keys: answer, confidence, confidence_label, context_used,
                    question, auto_selected, model_used
    """
    pipe = _load_pipeline(model_key)
    contexts = _load_contexts()

    auto_selected = False

    # Handle auto-selection
    if context_id == "auto" or context_id not in contexts:
        if context_id == "auto":
            best_id = find_best_context(question)
            if best_id and best_id in contexts:
                context_id = best_id
                auto_selected = True
            else:
                context_id = list(contexts.keys())[0] if contexts else None
        elif contexts:
            context_id = list(contexts.keys())[0]
        else:
            return {
                "answer": "Chưa có tài liệu ngữ cảnh. Vui lòng upload tài liệu trước.",
                "confidence": 0.0,
                "confidence_label": "Câu hỏi nằm ngoài ngữ cảnh",
                "context_used": "none",
                "question": question,
                "auto_selected": False,
                "model_used": model_key,
            }

    if not contexts or context_id not in contexts:
        return {
            "answer": "Không tìm thấy tài liệu ngữ cảnh phù hợp.",
            "confidence": 0.0,
            "confidence_label": "Câu hỏi nằm ngoài ngữ cảnh",
            "context_used": "none",
            "question": question,
            "auto_selected": auto_selected,
            "model_used": model_key,
        }

    context_text = normalize_for_bert(contexts[context_id]["content"])
    clean_question = normalize_for_bert(question)

    # Fallback mode
    if isinstance(pipe, dict) and pipe.get("mode") == "fallback":
        result = _fallback_answer(clean_question, context_text)
        return {
            "answer": result["answer"],
            "confidence": result["confidence"],
            "confidence_label": interpret_confidence(result["confidence"]),
            "context_used": contexts[context_id]["title"],
            "question": question,
            "auto_selected": auto_selected,
            "model_used": f"{model_key} (fallback)",
        }

    # Chunk long context
    chunks = truncate_for_bert(context_text)
    best_result = None

    try:
        for chunk in chunks:
            try:
                result = pipe(question=clean_question, context=chunk)
                if best_result is None or result["score"] > best_result["score"]:
                    best_result = result
            except Exception as e:
                logger.warning("Error processing chunk: %s", str(e))
                continue
    except Exception as e:
        logger.error("QA pipeline error: %s. Using fallback.", str(e))
        result = _fallback_answer(clean_question, context_text)
        return {
            "answer": result["answer"],
            "confidence": result["confidence"],
            "confidence_label": interpret_confidence(result["confidence"]),
            "context_used": contexts[context_id]["title"],
            "question": question,
            "auto_selected": auto_selected,
            "model_used": f"{model_key} (fallback)",
        }

    if best_result is None:
        result = _fallback_answer(clean_question, context_text)
        return {
            "answer": result["answer"],
            "confidence": result["confidence"],
            "confidence_label": interpret_confidence(result["confidence"]),
            "context_used": contexts[context_id]["title"],
            "question": question,
            "auto_selected": auto_selected,
            "model_used": f"{model_key} (fallback)",
        }

    confidence = round(best_result["score"], 4)
    answer_text = best_result["answer"]
    
    # Intercept extremely low confidence answers (likely arbitrary tokens)
    if confidence < 0.05:
        answer_text = "Xin lỗi, tôi không tìm thấy câu trả lời phù hợp trong tài liệu ngữ cảnh này."

    return {
        "answer": answer_text,
        "confidence": confidence,
        "confidence_label": interpret_confidence(confidence),
        "context_used": contexts[context_id]["title"],
        "question": question,
        "auto_selected": auto_selected,
        "model_used": model_key,
    }
