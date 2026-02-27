"""
Module 5: Pipeline Orchestrator
=================================
End-to-end pipeline that processes all raw tickets through:
1. Text Cleaning
2. NLP Preprocessing
3. Named Entity Recognition
4. Annotation

Returns a complete enriched Pandas DataFrame.
"""

import pandas as pd
from src.cleaning import clean_ticket
from src.preprocessing import preprocess
from src.ner import run_ner
from src.annotator import annotate_ticket


def process_single_ticket(row: dict, apply_spell_check: bool = True) -> dict:
    """
    Process one ticket row through the full pipeline.

    Args:
        row: Dict with keys: ticket_id, subject, body, source
        apply_spell_check: Whether to run spell correction (slower)

    Returns:
        Enriched dict with all pipeline outputs
    """
    ticket_id = row.get("ticket_id", "")
    subject = str(row.get("subject", ""))
    body = str(row.get("body", ""))
    source = str(row.get("source", ""))

    # Combine subject + body for full context
    raw_text = f"{subject}. {body}"

    # ── Step 1: Clean ──────────────────────────────────────────
    cleaned = clean_ticket(raw_text, apply_spell_check=apply_spell_check)

    # ── Step 2: Preprocess ─────────────────────────────────────
    nlp_result = preprocess(cleaned)

    # ── Step 3: NER ────────────────────────────────────────────
    ner_result = run_ner(cleaned)

    # ── Step 4: Annotate ───────────────────────────────────────
    annotations = annotate_ticket(cleaned)

    return {
        "ticket_id": ticket_id,
        "source": source,
        "subject": subject,
        "raw_text": body,
        "cleaned_text": cleaned,
        # Preprocessing outputs
        "sentence_count": len(nlp_result["sentences"]),
        "token_count": len(nlp_result["tokens"]),
        "tokens": " ".join(nlp_result["tokens_no_stop"][:20]),  # first 20 meaningful tokens
        "lemmas": " ".join(nlp_result["lemmas"][:20]),          # first 20 lemmas
        "pos_tags": str(nlp_result["pos_tags"][:10]),           # first 10 POS tags
        # NER outputs
        "entities": ner_result["entities_str"],
        "entity_count": len(ner_result["entities"]),
        # Annotation outputs
        "category": annotations["category"],
        "priority": annotations["priority"],
        "sentiment": annotations["sentiment"],
        "intent": annotations["intent"],
        "polarity_score": annotations["polarity_score"],
    }


def run_pipeline(csv_path: str, apply_spell_check: bool = True) -> pd.DataFrame:
    """
    Run the full pipeline on all tickets in a CSV file.

    Args:
        csv_path: Path to raw tickets CSV
        apply_spell_check: Toggle spell correction (set False for faster runs)

    Returns:
        Pandas DataFrame with all enriched columns
    """
    df_raw = pd.read_csv(csv_path)
    print(f"\n{'='*60}")
    print(f"  NLP Ticket Processing Pipeline")
    print(f"{'='*60}")
    print(f"  Loaded {len(df_raw)} tickets from: {csv_path}")
    print(f"  Spell Check: {'ON' if apply_spell_check else 'OFF'}")
    print(f"{'='*60}\n")

    results = []
    total = len(df_raw)

    for idx, row in df_raw.iterrows():
        ticket_num = idx + 1
        ticket_id = row.get("ticket_id", f"T{ticket_num:03d}")

        print(f"  [{ticket_num:>3}/{total}] Processing {ticket_id}...", end="\r")

        try:
            result = process_single_ticket(row.to_dict(), apply_spell_check=apply_spell_check)
        except Exception as e:
            print(f"\n  [WARNING] Failed to process {ticket_id}: {e}")
            result = {
                "ticket_id": ticket_id,
                "source": row.get("source", ""),
                "subject": row.get("subject", ""),
                "raw_text": row.get("body", ""),
                "cleaned_text": "",
                "sentence_count": 0,
                "token_count": 0,
                "tokens": "",
                "lemmas": "",
                "pos_tags": "",
                "entities": "NONE",
                "entity_count": 0,
                "category": "general",
                "priority": "medium",
                "sentiment": "neutral",
                "intent": "inquiry",
                "polarity_score": 0.0,
            }
        results.append(result)

    print(f"\n\n  ✓ Pipeline complete! Processed {total} tickets.\n")
    return pd.DataFrame(results)


if __name__ == "__main__":
    df = run_pipeline("data/raw/sample_tickets.csv", apply_spell_check=False)
    print(df[["ticket_id", "category", "priority", "sentiment", "intent"]].head(10))
