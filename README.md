# 🎫 Customer Support Ticket Cleaning & Annotation System

A complete NLP preprocessing and annotation pipeline for customer support tickets using **spaCy**, **NLTK**, **TextBlob**, and **Pandas**.

## 📁 Project Structure

```
NLP CUSTOMBER CLEANING SYSTEM/
├── main.py                        # Entry point — run this!
├── requirements.txt               # Dependencies
├── data/
│   └── raw/
│       └── sample_tickets.csv     # 55 synthetic noisy tickets
├── output/
│   ├── cleaned_annotated.csv      # Final labeled dataset
│   └── report.html                # Visual HTML report
└── src/
    ├── cleaning.py                # HTML removal, spell fix, normalization
    ├── preprocessing.py           # Tokenization, stopwords, lemmatization, POS
    ├── ner.py                     # Named Entity Recognition (spaCy)
    ├── annotator.py               # Category, priority, sentiment, intent labels
    ├── pipeline.py                # End-to-end orchestrator
    └── reporter.py                # CSV export + HTML report generator
```

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Download NLP Models
```bash
python -m spacy download en_core_web_sm
python -m textblob.download_corpora
```

### 3. Run the Pipeline
```bash
# Full run (with spell check — accurate but slower)
python main.py

# Fast run (skip spell check)
python main.py --no-spell-check

# Custom input CSV
python main.py --input data/raw/my_tickets.csv
```

## 📊 Output Columns

| Column | Description |
|--------|-------------|
| `ticket_id` | Unique ticket identifier |
| `raw_text` | Original noisy text |
| `cleaned_text` | After HTML removal, spell fix, normalization |
| `tokens` | Meaningful word tokens (stop words removed) |
| `lemmas` | Root forms of content words |
| `pos_tags` | Part-of-speech tags |
| `entities` | Named entities found (ORG, DATE, MONEY, etc.) |
| `category` | `billing` / `technical` / `account` / `general` |
| `priority` | `high` / `medium` / `low` |
| `sentiment` | `positive` / `neutral` / `negative` |
| `intent` | `complaint` / `request` / `inquiry` / `feedback` |
| `polarity_score` | TextBlob sentiment score (-1 to +1) |

## 🛠️ Technologies

| Tool | Purpose |
|------|---------|
| **spaCy** `en_core_web_sm` | NER, lemmatization |
| **NLTK** | Tokenization, stopwords, POS tagging |
| **TextBlob** | Spell correction, sentiment analysis |
| **Pandas** | Data processing, CSV I/O |
