"""
BERT Question Answering Service.

Uses a pre-trained BERT model fine-tuned on SQuAD 2.0 to extract answers
from context documents.  The model is loaded once (singleton) when the
application starts, so subsequent requests are fast.
"""
import json
import os
import logging
from typing import Dict, List, Optional

from app.config import QA_MODEL_NAME, CONTEXT_DIR

logger = logging.getLogger(__name__)

# ── Global singleton ────────────────────────────────────
_qa_pipeline = None
_contexts: Dict[str, dict] = {}


def _load_pipeline():
    """Lazy-load the BERT QA pipeline."""
    global _qa_pipeline
    if _qa_pipeline is None:
        logger.info("Loading QA model: %s  (this may take a minute) …", QA_MODEL_NAME)
        try:
            from transformers import pipeline
            _qa_pipeline = pipeline("question-answering", model=QA_MODEL_NAME, device=-1)
            logger.info("QA model loaded successfully.")
        except Exception as e:
            logger.error("Failed to load QA pipeline: %s. Using fallback mode.", str(e))
            _qa_pipeline = {"mode": "fallback"}
    return _qa_pipeline


def _load_contexts() -> Dict[str, dict]:
    """Load context documents from JSON file."""
    global _contexts
    if not _contexts:
        ctx_file = os.path.join(CONTEXT_DIR, "sample_contexts.json")
        if os.path.exists(ctx_file):
            with open(ctx_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            _contexts = {item["id"]: item for item in data}
            logger.info("Loaded %d context documents.", len(_contexts))
        else:
            logger.warning("No context file found at %s", ctx_file)
    return _contexts


# ── Public API ──────────────────────────────────────────

def get_available_contexts() -> List[dict]:
    """Return a list of available context documents (id, title, preview)."""
    contexts = _load_contexts()
    return [
        {
            "id": ctx["id"],
            "title": ctx["title"],
            "preview": ctx["content"][:150] + "…" if len(ctx["content"]) > 150 else ctx["content"],
        }
        for ctx in contexts.values()
    ]


def _fallback_answer(question: str, context: str) -> dict:
    """
    Fallback answer extraction when BERT is unavailable.
    Finds the sentence most similar to the question using keyword overlap.
    """
    import re
    
    # Split context into sentences
    sentences = re.split(r'(?<=[.!?])\s+', context.strip())
    
    # Normalize question
    q_words = set(question.lower().split())
    q_words = {w for w in q_words if len(w) > 3}  # Remove short words
    
    best_sentence = ""
    best_score = 0
    
    for sent in sentences:
        sent_words = set(sent.lower().split())
        overlap = len(q_words & sent_words)
        if overlap > best_score:
            best_score = overlap
            best_sentence = sent.strip()
    
    confidence = min(best_score / max(1, len(q_words)), 1.0) if q_words else 0.5
    
    if not best_sentence:
        best_sentence = sentences[0] if sentences else "No answer found."
        confidence = 0.1
    
    return {
        "answer": best_sentence[:200],  # Limit answer length
        "confidence": round(confidence, 4),
    }


def answer_question(question: str, context_id: str = "general") -> dict:
    """
    Answer a question given a context document ID.

    Returns
    -------
    dict  with keys: answer, confidence, context_used, question
    """
    pipe = _load_pipeline()
    contexts = _load_contexts()

    if context_id not in contexts:
        # Fall back to the first available context
        if contexts:
            context_id = list(contexts.keys())[0]
        else:
            return {
                "answer": "No context documents are available. Please upload documents first.",
                "confidence": 0.0,
                "context_used": "none",
                "question": question,
            }

    context_text = contexts[context_id]["content"]

    # If we're in fallback mode, use keyword matching
    if isinstance(pipe, dict) and pipe.get("mode") == "fallback":
        result = _fallback_answer(question, context_text)
        return {
            "answer": result["answer"],
            "confidence": result["confidence"],
            "context_used": contexts[context_id]["title"],
            "question": question,
        }
    
    # BERT has a 512-token limit; for long contexts we chunk and pick the best answer
    max_chunk = 1800  # characters
    chunks = [context_text[i : i + max_chunk] for i in range(0, len(context_text), max_chunk - 200)]

    best_result = None
    try:
        for chunk in chunks:
            try:
                result = pipe(question=question, context=chunk)
                if best_result is None or result["score"] > best_result["score"]:
                    best_result = result
            except Exception as e:
                logger.warning("Error processing chunk: %s", str(e))
                continue
    except Exception as e:
        logger.error("QA pipeline error: %s. Using fallback.", str(e))
        result = _fallback_answer(question, context_text)
        return {
            "answer": result["answer"],
            "confidence": result["confidence"],
            "context_used": contexts[context_id]["title"],
            "question": question,
        }

    if best_result is None:
        # Fallback to keyword matching
        result = _fallback_answer(question, context_text)
        return {
            "answer": result["answer"],
            "confidence": result["confidence"],
            "context_used": contexts[context_id]["title"],
            "question": question,
        }

    return {
        "answer": best_result["answer"],
        "confidence": round(best_result["score"], 4),
        "context_used": contexts[context_id]["title"],
        "question": question,
    }
