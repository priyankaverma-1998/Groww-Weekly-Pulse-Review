import csv
import re
import json
# pyrefly: ignore [missing-import]
import emoji
# pyrefly: ignore [missing-import]
from langdetect import detect, LangDetectException

# Regex patterns for basic PII stripping
PII_PATTERNS = [
    r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+', # Emails
    r'\b\d{3}[-.]?\d{4}\b|\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', # Phone numbers
    r'Username:\s*\w+', # Explicit usernames
]

# Regex for Devanagari script (Hindi characters)
DEVANAGARI_PATTERN = re.compile(r'[\u0900-\u097F]')

def strip_pii(text: str) -> str:
    """Removes PII from text using regex."""
    if not text:
        return ""
    sanitized = text
    for pattern in PII_PATTERNS:
        sanitized = re.sub(pattern, '[REDACTED]', sanitized)
    return sanitized

def is_valid_review(text: str) -> bool:
    """
    Checks if a review meets the quality standards:
    1. At least 8 words.
    2. No emojis.
    3. Not in Hindi (detected via script or langdetect).
    """
    if not text:
        return False
        
    # 1. Less than 8 words
    if len(text.split()) < 8:
        return False
        
    # 2. Contains emojis
    if emoji.emoji_count(text) > 0:
        return False
        
    # 3. Language check: Must be explicitly English
    # First, use a fast regex to catch any obvious non-Latin characters (like Devanagari, Tamil, etc.)
    # Tamil block is \u0B80-\u0BFF. But to be safe, we just rely on langdetect for overall classification.
    try:
        if detect(text) != 'en':
            return False
    except LangDetectException:
        # If language can't be detected (e.g. only numbers/punctuation), we reject it just to be safe.
        return False
        
    return True

def ingest_reviews(file_path: str):
    """Reads CSV from either Google Play or Apple App Store, sanitizes, and normalizes data."""
    reviews = []
    
    with open(file_path, mode='r', encoding='utf-8') as file:
        reader = csv.DictReader(file)
        headers = reader.fieldnames or []
        
        # Determine source based on headers
        if 'Package Name' in headers and 'Star Rating' in headers:
            source = 'Google Play Store'
        elif 'Apple ID' in headers and 'Review Rating' in headers:
            source = 'Apple App Store'
        else:
            # Fallback to generic dummy schema if needed
            source = 'Unknown'
            
        for row in reader:
            if source == 'Google Play Store':
                date = row.get('Review Submit Date and Time', '')
                rating = row.get('Star Rating', '')
                title = row.get('Review Title', '')
                raw_text = row.get('Review Text', '')
            elif source == 'Apple App Store':
                date = row.get('Review Date', '')
                rating = row.get('Review Rating', '')
                title = row.get('Review Title', '')
                raw_text = row.get('Review Text', '')
            else:
                date = row.get('date', '')
                rating = row.get('rating', '')
                title = row.get('title', '')
                raw_text = row.get('text', '')
                
            # Discard invalid reviews (less than 8 words, emojis, Hindi)
            if not is_valid_review(raw_text):
                continue
                
            # Sanitize text
            sanitized_text = strip_pii(raw_text)
            
            # Structure data
            review = {
                "source": source,
                "date": date,
                "rating": rating,
                "title": title,
                "text": sanitized_text
            }
            reviews.append(review)
            
    return reviews

def format_for_llm(reviews: list) -> str:
    """Formats the list of reviews into a JSON string for LLM consumption."""
    return json.dumps(reviews, indent=2)

if __name__ == "__main__":
    print("--- Starting Phase 2: Data Ingestion & Sanitization ---")
    
    # Process Google Play Store export
    google_reviews = ingest_reviews("groww_google_reviews.csv")
    print(f"Ingested, cleaned, and sanitized {len(google_reviews)} valid reviews from Google Play Store.")
    
    # Process Apple App Store export
    try:
        apple_reviews = ingest_reviews("groww_apple_reviews.csv")
        print(f"Ingested, cleaned, and sanitized {len(apple_reviews)} valid reviews from Apple App Store.")
    except FileNotFoundError:
        print("Apple App Store export not found. Skipping.")
        apple_reviews = []
    
    # Combine
    all_reviews = google_reviews + apple_reviews
    print(f"\nTotal combined valid reviews: {len(all_reviews)}")
    
    structured_data = format_for_llm(all_reviews)
    
    if all_reviews:
        print("\n--- Sample Structured Output (First 2) ---")
        sample_output = json.dumps(all_reviews[:2], indent=2)
        print(sample_output)
    
    print("\nPhase 2 Milestone successfully updated with advanced data filtering.")
