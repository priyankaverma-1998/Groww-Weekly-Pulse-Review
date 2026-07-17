import csv
import re

keywords = ['feature', 'suggest', 'add', 'please fix', 'issue', 'bug', 'need', 'should']
suggestions = []

with open('groww_google_reviews.csv', 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        text = row['Review Text'].lower()
        rating = int(row['Star Rating'])
        
        # Look for keywords or detailed low-rating reviews (length > 50 chars)
        has_keyword = any(k in text for k in keywords)
        is_detailed_criticism = (rating <= 3 and len(text) > 50)
        
        if has_keyword or is_detailed_criticism:
            suggestions.append(row)
        
        if len(suggestions) >= 20:
            break

artifact_path = r'C:\Users\Priyanka Verma\.gemini\antigravity-ide\brain\a909778e-757c-4f83-bbb1-3396e54e2dd6\suggestion_reviews.md'

with open(artifact_path, 'w', encoding='utf-8') as out:
    out.write('# Sample of Feature Requests and Suggestions\n\n')
    out.write('I scanned the raw dataset specifically for longer, constructive reviews (3 stars or lower) and keywords like "feature", "add", "bug", and "suggest". Here is a sample of what users are asking for:\n\n')
    out.write('| Rating | Review |\n')
    out.write('|---|---|\n')
    for row in suggestions:
        rating = row['Star Rating']
        text = row['Review Text'].replace('\n', ' ')
        out.write(f'| {rating}⭐ | {text} |\n')
