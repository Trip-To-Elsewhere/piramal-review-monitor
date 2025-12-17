"""
Google Play Store Review Scraper
Scrapes reviews from multiple apps for sentiment analysis
"""

from google_play_scraper import Sort, reviews
import pandas as pd
from datetime import datetime
import json
import os


class PlayStoreReviewScraper:
    """Scraper for Google Play Store app reviews"""

    def __init__(self, output_dir="reviews_data"):
        """
        Initialize the scraper

        Args:
            output_dir: Directory to save scraped reviews
        """
        self.output_dir = output_dir
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

    def scrape_reviews(self, app_id, country='us', language='en', count=1000, sort_order=Sort.NEWEST):
        """
        Scrape reviews for a single app

        Args:
            app_id: Google Play Store app ID (e.g., 'com.example.app')
            country: Country code for reviews (default: 'us')
            language: Language code for reviews (default: 'en')
            count: Number of reviews to fetch (default: 1000)
            sort_order: Sort order - Sort.NEWEST, Sort.MOST_RELEVANT, or Sort.RATING

        Returns:
            tuple: (reviews_list, continuation_token)
        """
        print(f"Scraping reviews for {app_id}...")

        try:
            result, continuation_token = reviews(
                app_id,
                lang=language,
                country=country,
                sort=sort_order,
                count=count
            )

            print(f"Successfully scraped {len(result)} reviews for {app_id}")
            return result, continuation_token

        except Exception as e:
            print(f"Error scraping {app_id}: {str(e)}")
            return [], None

    def scrape_all_reviews(self, app_id, country='us', language='en', max_reviews=5000):
        """
        Scrape all available reviews for an app (paginated)

        Args:
            app_id: Google Play Store app ID
            country: Country code for reviews
            language: Language code for reviews
            max_reviews: Maximum number of reviews to fetch

        Returns:
            list: All scraped reviews
        """
        all_reviews = []
        continuation_token = None

        while len(all_reviews) < max_reviews:
            batch_size = min(200, max_reviews - len(all_reviews))

            try:
                result, continuation_token = reviews(
                    app_id,
                    lang=language,
                    country=country,
                    sort=Sort.NEWEST,
                    count=batch_size,
                    continuation_token=continuation_token
                )

                all_reviews.extend(result)
                print(f"Fetched {len(all_reviews)} reviews so far...")

                if not continuation_token or len(result) == 0:
                    break

            except Exception as e:
                print(f"Error during pagination: {str(e)}")
                break

        return all_reviews

    def process_reviews(self, reviews_list):
        """
        Process raw reviews into structured format

        Args:
            reviews_list: List of review dictionaries from scraper

        Returns:
            pandas.DataFrame: Processed reviews
        """
        processed_data = []

        for review in reviews_list:
            processed_data.append({
                'review_id': review.get('reviewId'),
                'username': review.get('userName'),
                'user_image': review.get('userImage'),
                'review_text': review.get('content'),
                'rating': review.get('score'),
                'thumbs_up_count': review.get('thumbsUpCount'),
                'review_created_version': review.get('reviewCreatedVersion'),
                'review_date': review.get('at'),
                'reply_text': review.get('replyContent'),
                'reply_date': review.get('repliedAt'),
                'app_version': review.get('appVersion')
            })

        return pd.DataFrame(processed_data)

    def scrape_multiple_apps(self, app_ids, country='us', language='en', count_per_app=1000):
        """
        Scrape reviews for multiple apps

        Args:
            app_ids: List of app IDs or dict mapping app names to IDs
            country: Country code
            language: Language code
            count_per_app: Number of reviews to fetch per app

        Returns:
            dict: Dictionary mapping app IDs to DataFrames
        """
        results = {}

        # Handle both list and dict inputs
        if isinstance(app_ids, list):
            app_dict = {app_id: app_id for app_id in app_ids}
        else:
            app_dict = app_ids

        for app_name, app_id in app_dict.items():
            print(f"\n{'='*50}")
            print(f"Processing: {app_name}")
            print(f"{'='*50}")

            reviews_list, _ = self.scrape_reviews(
                app_id=app_id,
                country=country,
                language=language,
                count=count_per_app
            )

            if reviews_list:
                df = self.process_reviews(reviews_list)
                results[app_name] = df

                # Save individual app data
                self.save_reviews(df, app_name)

        return results

    def save_reviews(self, df, app_name):
        """
        Save reviews to CSV and JSON formats

        Args:
            df: DataFrame containing reviews
            app_name: Name of the app (used for filename)
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_name = app_name.replace('.', '_').replace(' ', '_')

        # Save as CSV
        csv_path = os.path.join(self.output_dir, f"{safe_name}_{timestamp}.csv")
        df.to_csv(csv_path, index=False, encoding='utf-8-sig')
        print(f"Saved CSV: {csv_path}")

        # Save as JSON
        json_path = os.path.join(self.output_dir, f"{safe_name}_{timestamp}.json")
        df.to_json(json_path, orient='records', indent=2, force_ascii=False)
        print(f"Saved JSON: {json_path}")

    def get_review_stats(self, df):
        """
        Get basic statistics about the reviews

        Args:
            df: DataFrame containing reviews

        Returns:
            dict: Statistics dictionary
        """
        stats = {
            'total_reviews': len(df),
            'average_rating': df['rating'].mean(),
            'rating_distribution': df['rating'].value_counts().to_dict(),
            'reviews_with_replies': df['reply_text'].notna().sum(),
            'date_range': {
                'earliest': df['review_date'].min(),
                'latest': df['review_date'].max()
            }
        }
        return stats


def main():
    """Example usage"""

    # Initialize scraper
    scraper = PlayStoreReviewScraper(output_dir="reviews_data")

    # Define your apps
    # Replace these with your actual app IDs from Google Play Store
    my_apps = {
        "Piramal Finance - Loans & More": "com.piramal.app.pchf",  # Main consumer app
        # "Arya": "com.arya.piramal",  # Uncomment if you want to scrape this too
        # "Piramal Sales Central": "com.piramal.app.sc",  # Uncomment if you want to scrape this too
    }

    # Scrape reviews for all apps
    print("Starting review scraping...")
    results = scraper.scrape_multiple_apps(
        app_ids=my_apps,
        country='us',
        language='en',
        count_per_app=1000  # Adjust as needed
    )

    # Display statistics for each app
    print("\n" + "="*50)
    print("SUMMARY STATISTICS")
    print("="*50)

    for app_name, df in results.items():
        print(f"\n{app_name}:")
        stats = scraper.get_review_stats(df)
        print(f"  Total Reviews: {stats['total_reviews']}")
        print(f"  Average Rating: {stats['average_rating']:.2f}")
        print(f"  Rating Distribution: {stats['rating_distribution']}")
        print(f"  Reviews with Developer Replies: {stats['reviews_with_replies']}")

    print(f"\n✓ All reviews saved to '{scraper.output_dir}' directory")


if __name__ == "__main__":
    main()
