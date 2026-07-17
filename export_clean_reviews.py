import csv
from data_ingestion import is_valid_review, strip_pii

artifact_path = r'C:\Users\Priyanka Verma\.gemini\antigravity-ide\brain\a909778e-757c-4f83-bbb1-3396e54e2dd6\all_cleaned_reviews.md'
csv_path = 'clean_reviews.csv'

valid_reviews = []

with open('groww_google_reviews.csv', 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        text = row['Review Text']
        if is_valid_review(text):
            row['Review Text'] = strip_pii(text).replace('\n', ' ')
            valid_reviews.append(row)

# 1. Export as a Markdown Artifact (for quick viewing)
with open(artifact_path, 'w', encoding='utf-8') as out:
    out.write(f'# All {len(valid_reviews)} Cleaned Reviews\n\n')
    out.write('This document contains all the valid reviews remaining after applying our strict filters (>= 8 words, no emojis, no Hindi).\n\n')
    out.write('| Date | Rating | Review |\n')
    out.write('|---|---|---|\n')
    for row in valid_reviews:
        date = row['Review Submit Date and Time'][:10]
        rating = row['Star Rating']
        text = row['Review Text']
        out.write(f'| {date} | {rating}⭐ | {text} |\n')

# 2. Export as CSV in the workspace (for Excel/Data usage)
if valid_reviews:
    with open(csv_path, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=valid_reviews[0].keys())
        writer.writeheader()
        writer.writerows(valid_reviews)

print(f"Successfully exported {len(valid_reviews)} reviews to markdown artifact and clean_reviews.csv")
