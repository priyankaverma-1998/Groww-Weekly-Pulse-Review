import csv

with open('groww_google_reviews.csv', 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    rows = []
    for _ in range(25):
        rows.append(next(reader))

artifact_path = r'C:\Users\Priyanka Verma\.gemini\antigravity-ide\brain\a909778e-757c-4f83-bbb1-3396e54e2dd6\sample_reviews.md'

with open(artifact_path, 'w', encoding='utf-8') as out:
    out.write('# Sample of 25 Real Groww Reviews\n\n')
    out.write('This is a direct sampling of the first 25 reviews downloaded from the Google Play Store (out of the 1,000 we fetched).\n\n')
    out.write('| Date | Rating | Review |\n')
    out.write('|---|---|---|\n')
    for row in rows:
        date = row['Review Submit Date and Time'][:10]
        rating = row['Star Rating']
        text = row['Review Text'].replace('\n', ' ')
        # Truncate text if too long
        if len(text) > 150:
            text = text[:147] + '...'
        out.write(f'| {date} | {rating}⭐ | {text} |\n')
