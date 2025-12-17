"""
Sentiment Analyzer for Google Play Store Reviews
Analyzes sentiment, extracts topics, and generates insights
"""

import pandas as pd
import numpy as np
from collections import Counter
import re
import os
import json
from datetime import datetime


class ReviewSentimentAnalyzer:
    """Comprehensive sentiment analysis for app reviews"""

    def __init__(self):
        """Initialize the analyzer"""
        # Common positive and negative words for basic sentiment analysis
        self.positive_words = {
            'good', 'great', 'excellent', 'best', 'amazing', 'wonderful', 'fantastic',
            'love', 'perfect', 'awesome', 'outstanding', 'superb', 'helpful', 'easy',
            'fast', 'quick', 'efficient', 'satisfied', 'happy', 'thank', 'thanks',
            'recommended', 'useful', 'nice', 'smooth', 'simple', 'convenient'
        }

        self.negative_words = {
            'bad', 'worst', 'terrible', 'poor', 'horrible', 'awful', 'useless',
            'hate', 'disappointed', 'disappointing', 'frustrating', 'frustrate',
            'slow', 'crash', 'bug', 'problem', 'issue', 'error', 'fail', 'failed',
            'waste', 'scam', 'fraud', 'pathetic', 'rubbish', 'garbage', 'difficult',
            'complicated', 'confusing', 'worst', 'rejected', 'reject', 'denied'
        }

    def load_reviews(self, csv_path):
        """
        Load reviews from CSV file

        Args:
            csv_path: Path to the CSV file

        Returns:
            pandas.DataFrame: Loaded reviews
        """
        print(f"Loading reviews from {csv_path}...")
        df = pd.read_csv(csv_path)
        print(f"Loaded {len(df)} reviews")
        return df

    def basic_sentiment_score(self, text):
        """
        Calculate basic sentiment score based on word matching

        Args:
            text: Review text

        Returns:
            float: Sentiment score (-1 to 1)
        """
        if pd.isna(text):
            return 0

        text_lower = text.lower()
        words = re.findall(r'\b\w+\b', text_lower)

        positive_count = sum(1 for word in words if word in self.positive_words)
        negative_count = sum(1 for word in words if word in self.negative_words)

        total = positive_count + negative_count
        if total == 0:
            return 0

        return (positive_count - negative_count) / total

    def classify_sentiment(self, rating, text_sentiment):
        """
        Classify sentiment based on rating and text analysis

        Args:
            rating: Star rating (1-5)
            text_sentiment: Text-based sentiment score

        Returns:
            str: Sentiment label (Positive, Negative, Neutral, Mixed)
        """
        # Primary classification based on rating
        if rating >= 4:
            return 'Positive'
        elif rating <= 2:
            return 'Negative'
        else:
            # For 3-star reviews, use text sentiment
            if text_sentiment > 0.2:
                return 'Mixed-Positive'
            elif text_sentiment < -0.2:
                return 'Mixed-Negative'
            else:
                return 'Neutral'

    def extract_keywords(self, text, top_n=10):
        """
        Extract common keywords from text

        Args:
            text: Input text
            top_n: Number of top keywords to extract

        Returns:
            list: Top keywords with counts
        """
        if pd.isna(text):
            return []

        # Remove common stop words
        stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'is', 'are', 'was', 'were', 'be', 'been', 'being',
            'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could',
            'should', 'may', 'might', 'must', 'can', 'this', 'that', 'these',
            'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they', 'my', 'your',
            'his', 'her', 'its', 'our', 'their', 'me', 'him', 'us', 'them',
            'am', 'not', 'no', 'yes', 'so', 'very', 'just', 'too', 'app'
        }

        text_lower = text.lower()
        words = re.findall(r'\b\w+\b', text_lower)
        filtered_words = [w for w in words if w not in stop_words and len(w) > 2]

        return Counter(filtered_words).most_common(top_n)

    def analyze_reviews(self, df):
        """
        Perform comprehensive sentiment analysis

        Args:
            df: DataFrame containing reviews

        Returns:
            pandas.DataFrame: Reviews with sentiment analysis
        """
        print("\nPerforming sentiment analysis...")

        # Calculate text-based sentiment score
        df['text_sentiment_score'] = df['review_text'].apply(self.basic_sentiment_score)

        # Classify overall sentiment
        df['sentiment'] = df.apply(
            lambda row: self.classify_sentiment(row['rating'], row['text_sentiment_score']),
            axis=1
        )

        # Calculate review length
        df['review_length'] = df['review_text'].apply(lambda x: len(str(x)) if pd.notna(x) else 0)
        df['word_count'] = df['review_text'].apply(
            lambda x: len(str(x).split()) if pd.notna(x) else 0
        )

        # Check if developer replied
        df['has_reply'] = df['reply_text'].notna()

        print("✓ Sentiment analysis complete")
        return df

    def generate_insights(self, df):
        """
        Generate insights from analyzed reviews

        Args:
            df: DataFrame with sentiment analysis

        Returns:
            dict: Insights dictionary
        """
        print("\nGenerating insights...")

        insights = {
            'overview': {
                'total_reviews': len(df),
                'average_rating': float(df['rating'].mean()),
                'median_rating': float(df['rating'].median()),
                'rating_std_dev': float(df['rating'].std())
            },
            'sentiment_distribution': df['sentiment'].value_counts().to_dict(),
            'rating_distribution': df['rating'].value_counts().sort_index().to_dict(),
            'engagement': {
                'reviews_with_replies': int(df['has_reply'].sum()),
                'reply_rate': float(df['has_reply'].mean() * 100),
                'avg_review_length': float(df['review_length'].mean()),
                'avg_word_count': float(df['word_count'].mean())
            },
            'temporal': {
                'date_range': {
                    'earliest': str(df['review_date'].min()),
                    'latest': str(df['review_date'].max())
                }
            }
        }

        # Top keywords by sentiment
        positive_reviews = df[df['sentiment'] == 'Positive']['review_text']
        negative_reviews = df[df['sentiment'] == 'Negative']['review_text']

        all_positive_text = ' '.join(positive_reviews.dropna().astype(str))
        all_negative_text = ' '.join(negative_reviews.dropna().astype(str))

        insights['keywords'] = {
            'positive_keywords': self.extract_keywords(all_positive_text, top_n=20),
            'negative_keywords': self.extract_keywords(all_negative_text, top_n=20)
        }

        # Find most helpful reviews
        insights['top_helpful_positive'] = df[df['rating'] >= 4].nlargest(
            5, 'thumbs_up_count'
        )[['username', 'rating', 'thumbs_up_count', 'review_text']].to_dict('records')

        insights['top_helpful_negative'] = df[df['rating'] <= 2].nlargest(
            5, 'thumbs_up_count'
        )[['username', 'rating', 'thumbs_up_count', 'review_text']].to_dict('records')

        print("✓ Insights generated")
        return insights

    def identify_issues(self, df):
        """
        Identify common issues from negative reviews

        Args:
            df: DataFrame with reviews

        Returns:
            dict: Common issues and themes
        """
        print("\nIdentifying common issues...")

        negative_reviews = df[df['rating'] <= 2]['review_text'].dropna()

        # Issue patterns to look for
        issue_patterns = {
            'app_crash': ['crash', 'crashing', 'freeze', 'freezing', 'hang', 'not responding'],
            'login_issues': ['login', 'log in', 'sign in', 'signin', 'password', 'otp'],
            'loan_rejection': ['reject', 'rejected', 'denial', 'denied', 'not approved', 'disapproved'],
            'customer_service': ['customer service', 'customer care', 'support', 'helpline', 'call center'],
            'slow_performance': ['slow', 'loading', 'taking time', 'takes forever', 'wait'],
            'update_issues': ['update', 'updated', 'new version', 'latest version'],
            'ui_ux': ['interface', 'ui', 'design', 'layout', 'confusing', 'complicated'],
            'document_upload': ['document', 'upload', 'photo', 'image', 'scan'],
            'payment_issues': ['payment', 'emi', 'transaction', 'amount', 'payment failed'],
            'interest_rates': ['interest', 'rate', 'charges', 'processing fee', 'hidden charges']
        }

        issue_counts = {}
        issue_examples = {}

        for issue_name, keywords in issue_patterns.items():
            count = 0
            examples = []

            for review in negative_reviews:
                review_lower = str(review).lower()
                if any(keyword in review_lower for keyword in keywords):
                    count += 1
                    if len(examples) < 3:  # Keep up to 3 examples
                        examples.append(review[:200] + '...' if len(review) > 200 else review)

            if count > 0:
                issue_counts[issue_name] = count
                issue_examples[issue_name] = examples

        # Sort by frequency
        sorted_issues = dict(sorted(issue_counts.items(), key=lambda x: x[1], reverse=True))

        print("✓ Issue identification complete")
        return {
            'issue_frequency': sorted_issues,
            'issue_examples': issue_examples,
            'total_negative_reviews': len(negative_reviews)
        }

    def save_analysis(self, df, insights, issues, output_dir="analysis_results"):
        """
        Save analysis results to files

        Args:
            df: Analyzed DataFrame
            insights: Insights dictionary
            issues: Issues dictionary
            output_dir: Output directory
        """
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        # Save analyzed reviews CSV
        csv_path = os.path.join(output_dir, f"analyzed_reviews_{timestamp}.csv")
        df.to_csv(csv_path, index=False, encoding='utf-8-sig')
        print(f"\n✓ Saved analyzed reviews: {csv_path}")

        # Save insights JSON
        insights_path = os.path.join(output_dir, f"insights_{timestamp}.json")
        with open(insights_path, 'w', encoding='utf-8') as f:
            json.dump(insights, f, indent=2, ensure_ascii=False)
        print(f"✓ Saved insights: {insights_path}")

        # Save issues JSON
        issues_path = os.path.join(output_dir, f"issues_{timestamp}.json")
        with open(issues_path, 'w', encoding='utf-8') as f:
            json.dump(issues, f, indent=2, ensure_ascii=False)
        print(f"✓ Saved issues analysis: {issues_path}")

        # Generate summary report
        self.generate_report(df, insights, issues, output_dir, timestamp)

    def generate_report(self, df, insights, issues, output_dir, timestamp):
        """
        Generate a human-readable text report

        Args:
            df: Analyzed DataFrame
            insights: Insights dictionary
            issues: Issues dictionary
            output_dir: Output directory
            timestamp: Timestamp string
        """
        report_path = os.path.join(output_dir, f"analysis_report_{timestamp}.txt")

        with open(report_path, 'w', encoding='utf-8') as f:
            f.write("="*70 + "\n")
            f.write("GOOGLE PLAY STORE REVIEW SENTIMENT ANALYSIS REPORT\n")
            f.write("="*70 + "\n\n")

            # Overview
            f.write("1. OVERVIEW\n")
            f.write("-" * 70 + "\n")
            f.write(f"Total Reviews Analyzed: {insights['overview']['total_reviews']}\n")
            f.write(f"Average Rating: {insights['overview']['average_rating']:.2f} / 5.0\n")
            f.write(f"Median Rating: {insights['overview']['median_rating']:.1f}\n")
            f.write(f"Rating Std Dev: {insights['overview']['rating_std_dev']:.2f}\n\n")

            # Sentiment Distribution
            f.write("2. SENTIMENT DISTRIBUTION\n")
            f.write("-" * 70 + "\n")
            for sentiment, count in insights['sentiment_distribution'].items():
                percentage = (count / insights['overview']['total_reviews']) * 100
                f.write(f"{sentiment}: {count} ({percentage:.1f}%)\n")
            f.write("\n")

            # Rating Distribution
            f.write("3. RATING DISTRIBUTION\n")
            f.write("-" * 70 + "\n")
            for rating in sorted(insights['rating_distribution'].keys()):
                count = insights['rating_distribution'][rating]
                percentage = (count / insights['overview']['total_reviews']) * 100
                stars = "★" * int(rating) + "☆" * (5 - int(rating))
                f.write(f"{stars} ({rating}): {count} ({percentage:.1f}%)\n")
            f.write("\n")

            # Engagement Metrics
            f.write("4. ENGAGEMENT METRICS\n")
            f.write("-" * 70 + "\n")
            f.write(f"Reviews with Developer Replies: {insights['engagement']['reviews_with_replies']}\n")
            f.write(f"Developer Reply Rate: {insights['engagement']['reply_rate']:.1f}%\n")
            f.write(f"Average Review Length: {insights['engagement']['avg_review_length']:.0f} characters\n")
            f.write(f"Average Word Count: {insights['engagement']['avg_word_count']:.0f} words\n\n")

            # Top Keywords
            f.write("5. TOP KEYWORDS IN POSITIVE REVIEWS\n")
            f.write("-" * 70 + "\n")
            for word, count in insights['keywords']['positive_keywords'][:15]:
                f.write(f"  {word}: {count}\n")
            f.write("\n")

            f.write("6. TOP KEYWORDS IN NEGATIVE REVIEWS\n")
            f.write("-" * 70 + "\n")
            for word, count in insights['keywords']['negative_keywords'][:15]:
                f.write(f"  {word}: {count}\n")
            f.write("\n")

            # Common Issues
            f.write("7. COMMON ISSUES IDENTIFIED\n")
            f.write("-" * 70 + "\n")
            f.write(f"Total Negative Reviews: {issues['total_negative_reviews']}\n\n")
            for issue, count in issues['issue_frequency'].items():
                percentage = (count / issues['total_negative_reviews']) * 100
                f.write(f"\n{issue.replace('_', ' ').title()}: {count} mentions ({percentage:.1f}%)\n")
                if issue in issues['issue_examples'] and issues['issue_examples'][issue]:
                    f.write("  Example reviews:\n")
                    for ex in issues['issue_examples'][issue][:2]:
                        f.write(f"  - \"{ex}\"\n")
            f.write("\n")

            # Top Helpful Reviews
            f.write("8. MOST HELPFUL POSITIVE REVIEWS\n")
            f.write("-" * 70 + "\n")
            for i, review in enumerate(insights['top_helpful_positive'][:3], 1):
                f.write(f"\n{i}. Rating: {review['rating']}/5, Helpful: {review['thumbs_up_count']}\n")
                f.write(f"   User: {review['username']}\n")
                text = review['review_text'][:200] + '...' if len(str(review['review_text'])) > 200 else review['review_text']
                f.write(f"   \"{text}\"\n")
            f.write("\n")

            f.write("9. MOST HELPFUL NEGATIVE REVIEWS\n")
            f.write("-" * 70 + "\n")
            for i, review in enumerate(insights['top_helpful_negative'][:3], 1):
                f.write(f"\n{i}. Rating: {review['rating']}/5, Helpful: {review['thumbs_up_count']}\n")
                f.write(f"   User: {review['username']}\n")
                text = review['review_text'][:200] + '...' if len(str(review['review_text'])) > 200 else review['review_text']
                f.write(f"   \"{text}\"\n")
            f.write("\n")

            f.write("="*70 + "\n")
            f.write("END OF REPORT\n")
            f.write("="*70 + "\n")

        print(f"✓ Saved analysis report: {report_path}")


def main():
    """Main execution function"""

    # Initialize analyzer
    analyzer = ReviewSentimentAnalyzer()

    # Load the most recent CSV file from reviews_data directory
    reviews_dir = "reviews_data"
    csv_files = [f for f in os.listdir(reviews_dir) if f.endswith('.csv')]

    if not csv_files:
        print("Error: No CSV files found in reviews_data directory")
        return

    # Get the most recent file
    latest_csv = max(csv_files, key=lambda f: os.path.getctime(os.path.join(reviews_dir, f)))
    csv_path = os.path.join(reviews_dir, latest_csv)

    print(f"Using file: {latest_csv}\n")

    # Load reviews
    df = analyzer.load_reviews(csv_path)

    # Perform sentiment analysis
    df_analyzed = analyzer.analyze_reviews(df)

    # Generate insights
    insights = analyzer.generate_insights(df_analyzed)

    # Identify issues
    issues = analyzer.identify_issues(df_analyzed)

    # Save all results
    analyzer.save_analysis(df_analyzed, insights, issues)

    # Print summary
    print("\n" + "="*70)
    print("ANALYSIS SUMMARY")
    print("="*70)
    print(f"Total Reviews: {len(df_analyzed)}")
    print(f"Average Rating: {insights['overview']['average_rating']:.2f}/5.0")
    print(f"\nSentiment Breakdown:")
    for sentiment, count in insights['sentiment_distribution'].items():
        print(f"  {sentiment}: {count}")
    print(f"\nTop Issues:")
    for issue, count in list(issues['issue_frequency'].items())[:5]:
        print(f"  {issue.replace('_', ' ').title()}: {count} mentions")
    print("\n✓ Analysis complete! Check the 'analysis_results' directory for detailed reports.")


if __name__ == "__main__":
    main()
