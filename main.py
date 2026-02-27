"""
main.py — Entry Point
======================
Customer Support Ticket Cleaning & Annotation System

Usage:
    python main.py                      # Run with spell check (accurate, slower)
    python main.py --no-spell-check     # Skip spell check (faster)
    python main.py --input custom.csv   # Use a custom CSV file

Outputs:
    output/cleaned_annotated.csv    — Labeled dataset for ML
    output/report.html              — Visual HTML report
"""

import sys
import os

# Add project root to path so 'src' imports work
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.pipeline import run_pipeline
from src.reporter import save_csv, generate_html_report, print_summary


def main():
    # ── Argument parsing (simple, no argparse dependency) ──────
    apply_spell_check = "--no-spell-check" not in sys.argv

    input_path = "data/raw/sample_tickets.csv"
    for i, arg in enumerate(sys.argv):
        if arg == "--input" and i + 1 < len(sys.argv):
            input_path = sys.argv[i + 1]

    output_csv = "output/cleaned_annotated.csv"
    output_html = "output/report.html"

    print("""
╔══════════════════════════════════════════════════════════════╗
║   Customer Support Ticket Cleaning & Annotation System       ║
║   NLP Pipeline  —  spaCy · NLTK · TextBlob · Pandas         ║
╚══════════════════════════════════════════════════════════════╝
    """)

    # ── Stage 1–4: Full Pipeline ───────────────────────────────
    print("  Stage 1/5 : Loading tickets")
    print("  Stage 2/5 : Cleaning text (HTML, emojis, spelling)")
    print("  Stage 3/5 : NLP preprocessing (tokenize, lemmatize, POS)")
    print("  Stage 4/5 : NER + Annotation")
    print()

    df = run_pipeline(input_path, apply_spell_check=apply_spell_check)

    # ── Stage 5: Export ────────────────────────────────────────
    print("  Stage 5/5 : Exporting results")
    save_csv(df, output_csv)
    generate_html_report(df, output_html)

    # ── Console Summary ────────────────────────────────────────
    print_summary(df)

    print("""
  ✅ All done!
  ─────────────────────────────────────────────
  📄 Dataset : output/cleaned_annotated.csv
  📊 Report  : output/report.html
  ─────────────────────────────────────────────
    """)


if __name__ == "__main__":
    main()
