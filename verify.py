import pandas as pd
import os

df = pd.read_csv('output/cleaned_annotated.csv')
print('Shape:', df.shape)
print()

for _, row in df.head(10).iterrows():
    print("=== " + str(row['ticket_id']) + " ===")
    print("  Category : " + str(row['category']))
    print("  Priority : " + str(row['priority']))
    print("  Sentiment: " + str(row['sentiment']))
    print("  Intent   : " + str(row['intent']))
    print("  Entities : " + str(row['entities']))
    cleaned = str(row['cleaned_text'])
    print("  Cleaned  : " + cleaned[:120])
    print()

html_size = os.path.getsize('output/report.html')
csv_size  = os.path.getsize('output/cleaned_annotated.csv')
print('report.html size : ' + str(html_size) + ' bytes')
print('CSV size         : ' + str(csv_size) + ' bytes')

print()
print("=== DISTRIBUTIONS ===")
print("CATEGORY:", dict(df['category'].value_counts()))
print("PRIORITY:", dict(df['priority'].value_counts()))
print("SENTIMENT:", dict(df['sentiment'].value_counts()))
print("INTENT:", dict(df['intent'].value_counts()))
