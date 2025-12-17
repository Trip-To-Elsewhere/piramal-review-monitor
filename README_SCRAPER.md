# Google Play Store Review Scraper

A Python tool to scrape and analyze reviews from your Google Play Store apps for sentiment analysis.

## Features

- Scrape reviews from multiple apps simultaneously
- Extract comprehensive review data:
  - Review text and ratings (1-5 stars)
  - Reviewer information and timestamps
  - Helpful votes count
  - App version information
  - Developer replies
- Export data to CSV and JSON formats
- Basic statistics and analytics
- Pagination support for large datasets

## Installation

1. Install the required dependencies:

```bash
pip install -r requirements.txt
```

## Finding Your App ID

Your Google Play Store app ID is the package name in the Play Store URL:

```
https://play.google.com/store/apps/details?id=com.example.myapp
                                               ^^^^^^^^^^^^^^^^^^^
                                               This is your app ID
```

For example:
- WhatsApp: `com.whatsapp`
- Instagram: `com.instagram.android`
- Twitter: `com.twitter.android`

## Usage

### Method 1: Edit the script directly

1. Open [playstore_review_scraper.py](playstore_review_scraper.py)
2. In the `main()` function, replace the example app IDs with your actual app IDs:

```python
my_apps = {
    "My App 1": "com.yourcompany.app1",  # Replace with your app ID
    "My App 2": "com.yourcompany.app2",  # Replace with your app ID
    "My App 3": "com.yourcompany.app3",  # Replace with your app ID
}
```

3. Run the script:

```bash
python playstore_review_scraper.py
```

### Method 2: Use the scraper as a module

```python
from playstore_review_scraper import PlayStoreReviewScraper

# Initialize
scraper = PlayStoreReviewScraper(output_dir="my_reviews")

# Scrape a single app
reviews, token = scraper.scrape_reviews(
    app_id="com.example.myapp",
    count=500
)

# Process and save
df = scraper.process_reviews(reviews)
scraper.save_reviews(df, "MyApp")

# Get statistics
stats = scraper.get_review_stats(df)
print(stats)
```

### Method 3: Use configuration file

Edit [app_config.json](app_config.json) with your app details and load it:

```python
import json
from playstore_review_scraper import PlayStoreReviewScraper

# Load config
with open('app_config.json', 'r') as f:
    config = json.load(f)

# Initialize and scrape
scraper = PlayStoreReviewScraper(
    output_dir=config['scraping_settings']['output_directory']
)

results = scraper.scrape_multiple_apps(
    app_ids=config['apps'],
    country=config['scraping_settings']['country'],
    language=config['scraping_settings']['language'],
    count_per_app=config['scraping_settings']['reviews_per_app']
)
```

## Configuration Options

### Country Codes
Use ISO 3166-1 alpha-2 country codes:
- `us` - United States
- `gb` - United Kingdom
- `in` - India
- `ca` - Canada
- `au` - Australia

### Language Codes
Use ISO 639-1 language codes:
- `en` - English
- `es` - Spanish
- `fr` - French
- `de` - German
- `hi` - Hindi

### Sort Order
```python
from google_play_scraper import Sort

# Available options:
Sort.NEWEST       # Most recent reviews first
Sort.MOST_RELEVANT  # Most relevant reviews
Sort.RATING       # Sorted by rating
```

## Output Format

Reviews are saved in both CSV and JSON formats in the `reviews_data` directory (or your specified output directory).

### CSV/JSON Fields

- `review_id` - Unique review identifier
- `username` - Reviewer's username
- `user_image` - URL to reviewer's profile image
- `review_text` - The review content
- `rating` - Star rating (1-5)
- `thumbs_up_count` - Number of helpful votes
- `review_created_version` - App version when review was created
- `review_date` - Date and time of review
- `reply_text` - Developer's reply (if any)
- `reply_date` - Date of developer reply
- `app_version` - Current app version

## Advanced Usage

### Scrape All Available Reviews (Paginated)

```python
scraper = PlayStoreReviewScraper()

# Get up to 5000 reviews
all_reviews = scraper.scrape_all_reviews(
    app_id="com.example.myapp",
    max_reviews=5000
)

df = scraper.process_reviews(all_reviews)
```

### Filter Reviews by Rating

```python
# Get only negative reviews (1-2 stars)
negative_reviews = df[df['rating'] <= 2]

# Get only positive reviews (4-5 stars)
positive_reviews = df[df['rating'] >= 4]
```

### Analyze Review Sentiment

Once you have the reviews, you can integrate with sentiment analysis tools:

```python
# Example with TextBlob (pip install textblob)
from textblob import TextBlob

def analyze_sentiment(text):
    if pd.isna(text):
        return 0
    return TextBlob(str(text)).sentiment.polarity

df['sentiment_score'] = df['review_text'].apply(analyze_sentiment)
```

## Rate Limiting

The Google Play Store may rate-limit your requests. Best practices:

- Don't scrape too frequently (space out requests)
- Use reasonable batch sizes (200-500 reviews per request)
- Add delays between requests if scraping many apps
- The library handles pagination automatically

## Troubleshooting

### Error: "Package not found"
- Double-check your app ID is correct
- Ensure the app is published and available in the specified country

### Error: "No reviews returned"
- The app might not have any reviews yet
- Try changing the country/language parameters
- The app might be restricted in certain regions

### Low review count
- Increase the `count` parameter
- Use `scrape_all_reviews()` for pagination
- Some apps may simply have fewer reviews

## Legal and Ethical Considerations

- Only scrape reviews for apps you own or have permission to analyze
- Respect Google's Terms of Service
- Don't use this for spam or malicious purposes
- Consider user privacy when sharing or publishing scraped data
- Be mindful of scraping frequency to avoid overloading servers

## Next Steps for Sentiment Analysis

After scraping reviews, you can:

1. Use NLP libraries like:
   - NLTK
   - spaCy
   - TextBlob
   - VADER (for social media sentiment)
   - Transformers (BERT, RoBERTa)

2. Perform analysis:
   - Sentiment classification (positive/negative/neutral)
   - Topic modeling (what users talk about)
   - Aspect-based sentiment (UI, performance, features)
   - Trend analysis over time

3. Visualization:
   - Word clouds
   - Sentiment trends
   - Rating distributions
   - Common complaints/praise

## License

This tool is for educational and personal use. Ensure compliance with Google Play Store Terms of Service.
