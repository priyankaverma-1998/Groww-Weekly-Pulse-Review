import csv
import requests
from datetime import datetime, timedelta
# pyrefly: ignore [missing-import]
from google_play_scraper import reviews, Sort
import logging

logging.basicConfig(level=logging.INFO)

# Calculate 12 weeks ago
TWELVE_WEEKS_AGO = datetime.now() - timedelta(weeks=12)

def fetch_google_reviews():
    logging.info("Fetching Google Play reviews for Groww...")
    result, _ = reviews(
        'com.nextbillion.groww',
        lang='en', # defaults to 'en'
        country='in', # defaults to 'us', but Groww is Indian
        sort=Sort.NEWEST,
        count=5000 # Fetch up to 5000
    )
    
    # Filter by date and format
    filtered_reviews = []
    for r in result:
        review_date = r.get('at')
        if review_date and review_date >= TWELVE_WEEKS_AGO:
            filtered_reviews.append({
                'Package Name': 'com.nextbillion.groww',
                'Star Rating': r.get('score'),
                'Review Submit Date and Time': review_date.isoformat() + 'Z',
                'Review Title': '', # Google play reviews don't always have a title separate in the scraper output
                'Review Text': r.get('content')
            })
            
    # Write to CSV
    if filtered_reviews:
        keys = filtered_reviews[0].keys()
        with open('groww_google_reviews.csv', 'w', newline='', encoding='utf-8') as output_file:
            dict_writer = csv.DictWriter(output_file, keys)
            dict_writer.writeheader()
            dict_writer.writerows(filtered_reviews)
        logging.info(f"Saved {len(filtered_reviews)} Google Play reviews to groww_google_reviews.csv")
    else:
        logging.info("No Google Play reviews found within the last 12 weeks.")

def fetch_apple_reviews():
    logging.info("Fetching Apple App Store reviews for Groww...")
    filtered_reviews = []
    
    # Apple RSS feed limits to 10 pages, 50 per page
    for page in range(1, 11):
        url = f'https://itunes.apple.com/in/rss/customerreviews/id=1404877547/sortBy=mostRecent/page={page}/json'
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(url, headers=headers)
        
        if response.status_code != 200:
            break
            
        data = response.json()
        entries = data.get('feed', {}).get('entry', [])
        
        # Apple RSS returns the App itself as the first entry sometimes.
        if not isinstance(entries, list):
            entries = [entries]
            
        for r in entries:
            # Skip the entry if it's the app info (doesn't have 'author')
            if 'author' not in r:
                continue
                
            review_date_str = r.get('updated', {}).get('label')
            if not review_date_str:
                continue
                
            # Parse date like 2026-07-15T11:08:22-07:00
            try:
                # Basic string parsing since Python 3 datetime handles fromisoformat easily in 3.11+
                review_date = datetime.fromisoformat(review_date_str)
                # Convert to naive or strip tz for comparison
                review_date = review_date.replace(tzinfo=None)
            except Exception:
                continue
                
            if review_date >= TWELVE_WEEKS_AGO:
                filtered_reviews.append({
                    'Apple ID': r.get('author', {}).get('name', {}).get('label', 'Unknown'),
                    'Review Date': review_date.isoformat() + 'Z',
                    'Review Rating': r.get('im:rating', {}).get('label', ''),
                    'Review Title': r.get('title', {}).get('label', ''),
                    'Review Text': r.get('content', {}).get('label', '')
                })
                
    # Write to CSV
    if filtered_reviews:
        keys = filtered_reviews[0].keys()
        with open('groww_apple_reviews.csv', 'w', newline='', encoding='utf-8') as output_file:
            dict_writer = csv.DictWriter(output_file, keys)
            dict_writer.writeheader()
            dict_writer.writerows(filtered_reviews)
        logging.info(f"Saved {len(filtered_reviews)} Apple App Store reviews to groww_apple_reviews.csv")
    else:
        logging.info("No Apple App Store reviews found within the last 12 weeks.")

if __name__ == "__main__":
    fetch_google_reviews()
    try:
        fetch_apple_reviews()
    except Exception as e:
        logging.error(f"Failed to fetch Apple reviews: {e}")
