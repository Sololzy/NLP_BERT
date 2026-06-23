"""
Named Entity Recognition (NER) Service using BERT.

Uses dslim/bert-base-NER to extract named entities from academic text.
Recognized entity types:
  PER  — Person names (people, authors)
  ORG  — Organizations (universities, companies)
  LOC  — Locations (cities, countries)
  MISC — Miscellaneous (events, nationalities, etc.)

This helps understand academic context better, e.g. identifying
professors, institutions, and subjects from student questions.
"""
import logging
from typing import List, Dict

from app.config import NER_MODEL_NAME
from app.utils.text_preprocess import clean_text

logger = logging.getLogger(__name__)

# ── Global singleton ────────────────────────────────────
_ner_pipeline = None

# Entity label colors/descriptions for frontend
ENTITY_LABELS = {
    "PER":  {"label": "Person",       "color": "#a78bfa"},  # Purple
    "ORG":  {"label": "Organization", "color": "#34d399"},  # Green
    "LOC":  {"label": "Location",     "color": "#60a5fa"},  # Blue
    "MISC": {"label": "Miscellaneous","color": "#fbbf24"},  # Yellow
}


def _load_pipeline():
    """Lazy-load the NER pipeline."""
    global _ner_pipeline
    if _ner_pipeline is None:
        logger.info("Loading NER model: %s …", NER_MODEL_NAME)
        try:
            from transformers import pipeline
            _ner_pipeline = pipeline(
                "ner",
                model=NER_MODEL_NAME,
                aggregation_strategy="simple",
                device=-1,
            )
            logger.info("NER model loaded successfully.")
        except Exception as e:
            logger.error("Failed to load NER pipeline: %s. Using fallback.", str(e))
            _ner_pipeline = {"mode": "fallback"}
    return _ner_pipeline


def _fallback_ner(text: str) -> List[Dict]:
    """Simple regex-based NER fallback (very limited)."""
    import re
    entities = []
    # Detect capitalized words sequences (naive person/org detection)
    for match in re.finditer(r'\b([A-Z][a-z]+ (?:[A-Z][a-z]+ ?)+)', text):
        entities.append({
            "text": match.group().strip(),
            "label": "PER",
            "label_name": "Person",
            "score": 0.5,
            "start": match.start(),
            "end": match.end(),
            "color": ENTITY_LABELS["PER"]["color"],
        })
    return entities[:10]  # Limit fallback results


def extract_entities(text: str) -> dict:
    """
    Extract named entities from the given text.

    Parameters
    ----------
    text : Input text (any academic content)

    Returns
    -------
    dict with keys: entities, entity_counts, model_used
    """
    pipe = _load_pipeline()
    cleaned = clean_text(text)

    # NER works best on shorter texts; limit input
    input_text = cleaned[:1500]

    if isinstance(pipe, dict) and pipe.get("mode") == "fallback":
        entities = _fallback_ner(input_text)
        return {
            "entities": entities,
            "entity_counts": _count_entities(entities),
            "model_used": "regex (fallback)",
            "text_length": len(cleaned),
        }

    try:
        raw_results = pipe(input_text)
        entities = []
        for ent in raw_results:
            # Normalize entity type (remove B- / I- prefixes if present)
            ent_type = ent.get("entity_group", ent.get("entity", "MISC"))
            ent_type = ent_type.replace("B-", "").replace("I-", "").upper()

            # Only include known types
            if ent_type not in ENTITY_LABELS:
                ent_type = "MISC"

            entities.append({
                "text": ent.get("word", "").strip(),
                "label": ent_type,
                "label_name": ENTITY_LABELS[ent_type]["label"],
                "score": round(float(ent.get("score", 0)), 4),
                "start": ent.get("start", 0),
                "end": ent.get("end", 0),
                "color": ENTITY_LABELS[ent_type]["color"],
            })

        # Filter out empty/short entities
        entities = [e for e in entities if len(e["text"]) > 1]

        return {
            "entities": entities,
            "entity_counts": _count_entities(entities),
            "model_used": NER_MODEL_NAME,
            "text_length": len(cleaned),
        }
    except Exception as e:
        logger.error("NER failed: %s. Using fallback.", str(e))
        entities = _fallback_ner(input_text)
        return {
            "entities": entities,
            "entity_counts": _count_entities(entities),
            "model_used": "regex (fallback)",
            "text_length": len(cleaned),
        }


def _count_entities(entities: List[Dict]) -> Dict[str, int]:
    """Count entities by type."""
    counts = {"PER": 0, "ORG": 0, "LOC": 0, "MISC": 0}
    for ent in entities:
        label = ent.get("label", "MISC")
        counts[label] = counts.get(label, 0) + 1
    return counts
