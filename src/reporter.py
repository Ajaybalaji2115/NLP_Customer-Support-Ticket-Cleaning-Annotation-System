"""
Module 6: Reporter
===================
Handles output and report generation:
- Saves enriched DataFrame to CSV
- Generates a styled HTML report with:
  - Pipeline summary statistics
  - Category / Priority / Sentiment / Intent distribution tables
  - Sample cleaned vs. raw text comparison
  - NER entity frequency table
"""

import os
import pandas as pd
from collections import Counter
from datetime import datetime


def save_csv(df: pd.DataFrame, output_path: str) -> None:
    """Save the processed DataFrame to a CSV file."""
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False, encoding="utf-8-sig")
    print(f"  ✓ CSV saved  → {output_path}")


def _distribution_table(df: pd.DataFrame, column: str) -> str:
    """Build an HTML table showing value distribution for a column."""
    counts = df[column].value_counts()
    total = len(df)
    rows = ""
    colors = {
        # Category
        "billing": "#e67e22", "technical": "#2980b9",
        "account": "#8e44ad", "general": "#27ae60",
        # Priority
        "high": "#e74c3c", "medium": "#f39c12", "low": "#2ecc71",
        # Sentiment
        "positive": "#27ae60", "neutral": "#7f8c8d", "negative": "#e74c3c",
        # Intent
        "complaint": "#e74c3c", "request": "#2980b9",
        "inquiry": "#f39c12", "feedback": "#27ae60",
    }
    for val, count in counts.items():
        pct = round(count / total * 100, 1)
        color = colors.get(val, "#555")
        bar_width = int(pct * 2)
        rows += f"""
        <tr>
          <td><span class="badge" style="background:{color}">{val}</span></td>
          <td>{count}</td>
          <td>
            <div class="bar-wrap">
              <div class="bar" style="width:{bar_width}px; background:{color}"></div>
              <span>{pct}%</span>
            </div>
          </td>
        </tr>"""
    return f"""
    <table class="stat-table">
      <thead><tr><th>{column.title()}</th><th>Count</th><th>Distribution</th></tr></thead>
      <tbody>{rows}</tbody>
    </table>"""


def _sample_comparison_table(df: pd.DataFrame, n: int = 8) -> str:
    """Build before/after text comparison table for first N tickets."""
    sample = df.head(n)
    rows = ""
    for _, row in sample.iterrows():
        raw = str(row.get("raw_text", ""))[:200].replace("<", "&lt;").replace(">", "&gt;")
        cleaned = str(row.get("cleaned_text", ""))[:200]
        rows += f"""
        <tr>
          <td class="ticket-id">{row['ticket_id']}</td>
          <td class="raw-text">{raw}...</td>
          <td class="clean-text">{cleaned}...</td>
          <td><span class="badge cat-{row['category']}">{row['category']}</span></td>
          <td><span class="badge pri-{row['priority']}">{row['priority']}</span></td>
          <td><span class="badge sen-{row['sentiment']}">{row['sentiment']}</span></td>
        </tr>"""
    return f"""
    <table class="sample-table">
      <thead>
        <tr>
          <th>ID</th><th>Raw Text (truncated)</th><th>Cleaned Text</th>
          <th>Category</th><th>Priority</th><th>Sentiment</th>
        </tr>
      </thead>
      <tbody>{rows}</tbody>
    </table>"""


def _entity_frequency_table(df: pd.DataFrame) -> str:
    """Build a table of most frequent entities found across all tickets."""
    all_entities = []
    for ents_str in df["entities"]:
        if ents_str and ents_str != "NONE":
            for e in ents_str.split(" | "):
                all_entities.append(e.strip())

    if not all_entities:
        return "<p>No entities found.</p>"

    counter = Counter(all_entities).most_common(20)
    rows = ""
    for i, (entity, count) in enumerate(counter, 1):
        rows += f"<tr><td>{i}</td><td><code>{entity}</code></td><td>{count}</td></tr>"

    return f"""
    <table class="stat-table">
      <thead><tr><th>#</th><th>Entity</th><th>Frequency</th></tr></thead>
      <tbody>{rows}</tbody>
    </table>"""


def generate_html_report(df: pd.DataFrame, output_path: str) -> None:
    """
    Generate a styled HTML report with statistics and samples.

    Args:
        df: Processed DataFrame
        output_path: Where to save report.html
    """
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    total = len(df)
    avg_tokens = round(df["token_count"].mean(), 1)
    avg_entities = round(df["entity_count"].mean(), 1)
    high_priority = len(df[df["priority"] == "high"])
    negative_tickets = len(df[df["sentiment"] == "negative"])
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cat_table = _distribution_table(df, "category")
    pri_table = _distribution_table(df, "priority")
    sen_table = _distribution_table(df, "sentiment")
    int_table = _distribution_table(df, "intent")
    sample_table = _sample_comparison_table(df)
    entity_table = _entity_frequency_table(df)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
  <title>NLP Ticket Annotation Report</title>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: 'Segoe UI', Arial, sans-serif;
      background: #0f1117;
      color: #e0e0e0;
      padding: 40px 20px;
    }}
    .container {{ max-width: 1200px; margin: 0 auto; }}
    /* Header */
    .header {{
      background: linear-gradient(135deg, #1a1f2e, #2d3561);
      border-radius: 16px;
      padding: 40px;
      margin-bottom: 30px;
      border: 1px solid #3d4f7c;
    }}
    .header h1 {{
      font-size: 2rem;
      color: #7eb2ff;
      margin-bottom: 8px;
    }}
    .header p {{ color: #8899bb; font-size: 0.95rem; }}
    /* KPI Cards */
    .kpi-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
      gap: 16px;
      margin-bottom: 30px;
    }}
    .kpi-card {{
      background: #1a1f2e;
      border-radius: 12px;
      padding: 24px;
      text-align: center;
      border: 1px solid #2d3561;
      transition: transform 0.2s;
    }}
    .kpi-card:hover {{ transform: translateY(-4px); }}
    .kpi-value {{
      font-size: 2.5rem;
      font-weight: 700;
      color: #7eb2ff;
    }}
    .kpi-label {{ color: #8899bb; font-size: 0.85rem; margin-top: 6px; }}
    /* Sections */
    .section {{
      background: #1a1f2e;
      border-radius: 12px;
      padding: 28px;
      margin-bottom: 24px;
      border: 1px solid #2d3561;
    }}
    .section h2 {{
      font-size: 1.2rem;
      color: #7eb2ff;
      margin-bottom: 20px;
      padding-bottom: 10px;
      border-bottom: 1px solid #2d3561;
    }}
    .grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 24px; }}
    /* Tables */
    .stat-table {{ width: 100%; border-collapse: collapse; }}
    .stat-table th {{
      text-align: left;
      padding: 10px 12px;
      background: #0f1117;
      color: #7eb2ff;
      font-size: 0.85rem;
      text-transform: uppercase;
      letter-spacing: 0.05em;
    }}
    .stat-table td {{ padding: 10px 12px; border-bottom: 1px solid #2d3561; font-size: 0.9rem; }}
    .stat-table tr:last-child td {{ border-bottom: none; }}
    .stat-table code {{
      background: #0f1117;
      padding: 2px 6px;
      border-radius: 4px;
      font-size: 0.85rem;
      color: #a8d8a8;
    }}
    .bar-wrap {{ display: flex; align-items: center; gap: 8px; }}
    .bar {{ height: 10px; border-radius: 5px; transition: width 0.3s; }}
    /* Sample table */
    .sample-table {{ width: 100%; border-collapse: collapse; font-size: 0.82rem; }}
    .sample-table th {{
      text-align: left; padding: 10px 8px;
      background: #0f1117; color: #7eb2ff;
      text-transform: uppercase; letter-spacing: 0.05em; font-size: 0.78rem;
    }}
    .sample-table td {{ padding: 10px 8px; border-bottom: 1px solid #2d3561; vertical-align: top; }}
    .sample-table tr:last-child td {{ border-bottom: none; }}
    .raw-text {{ color: #ff8888; max-width: 280px; word-break: break-word; }}
    .clean-text {{ color: #88ff88; max-width: 280px; word-break: break-word; }}
    .ticket-id {{ font-weight: 700; color: #7eb2ff; }}
    /* Badges */
    .badge {{
      display: inline-block;
      padding: 3px 10px;
      border-radius: 20px;
      font-size: 0.78rem;
      font-weight: 600;
      color: #fff;
    }}
    .cat-billing {{ background: #e67e22; }}
    .cat-technical {{ background: #2980b9; }}
    .cat-account {{ background: #8e44ad; }}
    .cat-general {{ background: #27ae60; }}
    .pri-high {{ background: #e74c3c; }}
    .pri-medium {{ background: #f39c12; }}
    .pri-low {{ background: #2ecc71; }}
    .sen-positive {{ background: #27ae60; }}
    .sen-neutral {{ background: #7f8c8d; }}
    .sen-negative {{ background: #e74c3c; }}
    /* Footer */
    .footer {{ text-align: center; color: #555; font-size: 0.8rem; margin-top: 30px; }}
    @media(max-width: 768px) {{ .grid-2 {{ grid-template-columns: 1fr; }} }}
  </style>
</head>
<body>
<div class="container">

  <!-- Header -->
  <div class="header">
    <h1>🎫 NLP Customer Support Ticket Report</h1>
    <p>Customer Support Ticket Cleaning &amp; Annotation System &nbsp;|&nbsp; Generated: {timestamp}</p>
  </div>

  <!-- KPI Cards -->
  <div class="kpi-grid">
    <div class="kpi-card">
      <div class="kpi-value">{total}</div>
      <div class="kpi-label">Total Tickets</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-value">{avg_tokens}</div>
      <div class="kpi-label">Avg Tokens / Ticket</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-value">{avg_entities}</div>
      <div class="kpi-label">Avg Entities / Ticket</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-value" style="color:#e74c3c">{high_priority}</div>
      <div class="kpi-label">High Priority Tickets</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-value" style="color:#e74c3c">{negative_tickets}</div>
      <div class="kpi-label">Negative Sentiment</div>
    </div>
  </div>

  <!-- Distribution Tables -->
  <div class="section">
    <h2>📊 Annotation Distributions</h2>
    <div class="grid-2">
      <div>
        <h3 style="color:#aaa;font-size:0.9rem;margin-bottom:12px;">CATEGORY</h3>
        {cat_table}
      </div>
      <div>
        <h3 style="color:#aaa;font-size:0.9rem;margin-bottom:12px;">PRIORITY</h3>
        {pri_table}
      </div>
    </div>
    <div class="grid-2" style="margin-top:24px">
      <div>
        <h3 style="color:#aaa;font-size:0.9rem;margin-bottom:12px;">SENTIMENT</h3>
        {sen_table}
      </div>
      <div>
        <h3 style="color:#aaa;font-size:0.9rem;margin-bottom:12px;">INTENT</h3>
        {int_table}
      </div>
    </div>
  </div>

  <!-- Sample Comparison -->
  <div class="section">
    <h2>🔍 Raw vs. Cleaned Text Samples (First 8 Tickets)</h2>
    <div style="overflow-x:auto">{sample_table}</div>
  </div>

  <!-- Entity Frequency -->
  <div class="section">
    <h2>🏷️ Top Named Entities Extracted (NER)</h2>
    {entity_table}
  </div>

  <div class="footer">
    Generated by NLP Customer Support Ticket Cleaning &amp; Annotation System
    &nbsp;|&nbsp; spaCy · NLTK · TextBlob · Pandas
  </div>
</div>
</body>
</html>"""

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"  ✓ HTML report → {output_path}")


def print_summary(df: pd.DataFrame) -> None:
    """Print a clean summary table to the console."""
    total = len(df)
    print(f"\n{'='*60}")
    print(f"  PIPELINE SUMMARY — {total} Tickets Processed")
    print(f"{'='*60}")

    for col in ["category", "priority", "sentiment", "intent"]:
        print(f"\n  {col.upper()} BREAKDOWN:")
        counts = df[col].value_counts()
        for val, cnt in counts.items():
            bar = "█" * int(cnt / total * 30)
            print(f"    {val:<12} {bar:<32} {cnt:>3} ({cnt/total*100:.1f}%)")

    print(f"\n  AVG TOKENS PER TICKET : {df['token_count'].mean():.1f}")
    print(f"  AVG ENTITIES PER TICKET: {df['entity_count'].mean():.1f}")
    print(f"{'='*60}\n")
