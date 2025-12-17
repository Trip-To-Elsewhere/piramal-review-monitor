"""
Automated Review Monitor
Runs scraping and sentiment analysis automatically and sends reports
"""

import os
import sys
from datetime import datetime
import json
from pathlib import Path

# Import our existing modules
from playstore_review_scraper import PlayStoreReviewScraper
from sentiment_analyzer import ReviewSentimentAnalyzer


class AutomatedReviewMonitor:
    """Automated monitoring system for app reviews"""

    def __init__(self, config_path="monitor_config.json"):
        """
        Initialize the monitor

        Args:
            config_path: Path to configuration file
        """
        self.config = self.load_config(config_path)
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    def load_config(self, config_path):
        """Load configuration from JSON file"""
        if os.path.exists(config_path):
            with open(config_path, 'r') as f:
                return json.load(f)
        else:
            # Default configuration
            return {
                "apps": {
                    "Piramal Finance - Loans & More": "com.piramal.app.pchf"
                },
                "scraping_settings": {
                    "country": "us",
                    "language": "en",
                    "reviews_per_app": 1000
                },
                "storage": {
                    "base_dir": "automated_reports",
                    "keep_history": True,
                    "max_history_days": 90
                },
                "notifications": {
                    "enabled": False,
                    "email": {
                        "recipient": "your-email@example.com",
                        "smtp_server": "smtp.gmail.com",
                        "smtp_port": 587,
                        "sender_email": "",
                        "sender_password": ""
                    }
                },
                "alerts": {
                    "rating_threshold": 3.0,
                    "negative_review_threshold": 50
                }
            }

    def create_run_directory(self):
        """Create directory for this run"""
        base_dir = self.config['storage']['base_dir']
        run_dir = os.path.join(base_dir, f"run_{self.timestamp}")

        os.makedirs(run_dir, exist_ok=True)
        os.makedirs(os.path.join(run_dir, "reviews"), exist_ok=True)
        os.makedirs(os.path.join(run_dir, "analysis"), exist_ok=True)

        return run_dir

    def scrape_reviews(self, run_dir):
        """
        Scrape reviews for all configured apps

        Args:
            run_dir: Directory to store results

        Returns:
            dict: Scraped results with file paths
        """
        print("\n" + "="*70)
        print("STEP 1: SCRAPING REVIEWS")
        print("="*70)

        scraper = PlayStoreReviewScraper(
            output_dir=os.path.join(run_dir, "reviews")
        )

        results = scraper.scrape_multiple_apps(
            app_ids=self.config['apps'],
            country=self.config['scraping_settings']['country'],
            language=self.config['scraping_settings']['language'],
            count_per_app=self.config['scraping_settings']['reviews_per_app']
        )

        # Get the file paths
        review_files = {}
        reviews_dir = os.path.join(run_dir, "reviews")
        for filename in os.listdir(reviews_dir):
            if filename.endswith('.csv'):
                review_files[filename] = os.path.join(reviews_dir, filename)

        print(f"\n✓ Scraped {len(results)} apps")
        return results, review_files

    def analyze_reviews(self, run_dir, review_files):
        """
        Perform sentiment analysis on scraped reviews

        Args:
            run_dir: Directory to store results
            review_files: Dictionary of review CSV files

        Returns:
            dict: Analysis results
        """
        print("\n" + "="*70)
        print("STEP 2: SENTIMENT ANALYSIS")
        print("="*70)

        analyzer = ReviewSentimentAnalyzer()
        all_analyses = {}

        for app_name, csv_path in review_files.items():
            print(f"\nAnalyzing {app_name}...")

            # Load reviews
            df = analyzer.load_reviews(csv_path)

            # Analyze
            df_analyzed = analyzer.analyze_reviews(df)
            insights = analyzer.generate_insights(df_analyzed)
            issues = analyzer.identify_issues(df_analyzed)

            # Save to run directory
            analysis_dir = os.path.join(run_dir, "analysis")
            analyzer.save_analysis(df_analyzed, insights, issues, analysis_dir)

            all_analyses[app_name] = {
                'dataframe': df_analyzed,
                'insights': insights,
                'issues': issues
            }

        print(f"\n✓ Analyzed {len(all_analyses)} apps")
        return all_analyses

    def generate_executive_summary(self, run_dir, analyses):
        """
        Generate executive summary report

        Args:
            run_dir: Directory to store results
            analyses: Analysis results from all apps

        Returns:
            dict: Summary statistics
        """
        print("\n" + "="*70)
        print("STEP 3: GENERATING EXECUTIVE SUMMARY")
        print("="*70)

        summary_path = os.path.join(run_dir, "EXECUTIVE_SUMMARY.txt")

        with open(summary_path, 'w', encoding='utf-8') as f:
            f.write("="*70 + "\n")
            f.write("AUTOMATED REVIEW MONITORING - EXECUTIVE SUMMARY\n")
            f.write("="*70 + "\n")
            f.write(f"Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Run ID: {self.timestamp}\n\n")

            for app_name, analysis in analyses.items():
                insights = analysis['insights']
                issues = analysis['issues']

                f.write("\n" + "-"*70 + "\n")
                f.write(f"APP: {app_name.replace('_', ' ').replace('.csv', '')}\n")
                f.write("-"*70 + "\n\n")

                # Key metrics
                avg_rating = insights['overview']['average_rating']
                total_reviews = insights['overview']['total_reviews']

                f.write("KEY METRICS:\n")
                f.write(f"  Average Rating: {avg_rating:.2f}/5.0\n")
                f.write(f"  Total Reviews: {total_reviews}\n")
                f.write(f"  Developer Reply Rate: {insights['engagement']['reply_rate']:.1f}%\n\n")

                # Alert status
                f.write("ALERT STATUS:\n")
                if avg_rating < self.config['alerts']['rating_threshold']:
                    f.write(f"  ⚠️  WARNING: Average rating ({avg_rating:.2f}) is below threshold "
                           f"({self.config['alerts']['rating_threshold']})\n")
                else:
                    f.write(f"  ✓ Rating is healthy\n")

                negative_count = insights['sentiment_distribution'].get('Negative', 0)
                negative_pct = (negative_count / total_reviews) * 100

                if negative_pct > self.config['alerts']['negative_review_threshold']:
                    f.write(f"  ⚠️  WARNING: Negative reviews ({negative_pct:.1f}%) exceed threshold "
                           f"({self.config['alerts']['negative_review_threshold']}%)\n")
                else:
                    f.write(f"  ✓ Negative review rate is acceptable ({negative_pct:.1f}%)\n")

                f.write("\n")

                # Sentiment breakdown
                f.write("SENTIMENT BREAKDOWN:\n")
                for sentiment, count in insights['sentiment_distribution'].items():
                    pct = (count / total_reviews) * 100
                    f.write(f"  {sentiment}: {count} ({pct:.1f}%)\n")
                f.write("\n")

                # Top 3 issues
                f.write("TOP 3 ISSUES:\n")
                for i, (issue, count) in enumerate(list(issues['issue_frequency'].items())[:3], 1):
                    pct = (count / issues['total_negative_reviews']) * 100 if issues['total_negative_reviews'] > 0 else 0
                    f.write(f"  {i}. {issue.replace('_', ' ').title()}: {count} mentions ({pct:.1f}%)\n")
                f.write("\n")

                # Trend (if historical data available)
                f.write("RECOMMENDATIONS:\n")
                if avg_rating < 3.5:
                    f.write("  • Urgent: Address critical issues in negative reviews\n")
                    f.write("  • Focus on top 3 issues identified above\n")
                    f.write("  • Increase customer support response quality\n")
                elif avg_rating < 4.0:
                    f.write("  • Monitor negative feedback closely\n")
                    f.write("  • Continue addressing user concerns\n")
                else:
                    f.write("  • App is performing well\n")
                    f.write("  • Continue current practices\n")
                    f.write("  • Leverage positive reviews for marketing\n")

            f.write("\n" + "="*70 + "\n")
            f.write("END OF SUMMARY\n")
            f.write("="*70 + "\n")

        print(f"✓ Executive summary saved: {summary_path}")
        return summary_path

    def send_notification(self, run_dir, summary_path):
        """
        Send email notification with results

        Args:
            run_dir: Directory with results
            summary_path: Path to executive summary
        """
        if not self.config['notifications']['enabled']:
            print("\n✓ Notifications disabled, skipping email")
            return

        print("\n" + "="*70)
        print("STEP 4: SENDING NOTIFICATIONS")
        print("="*70)

        try:
            import smtplib
            from email.mime.multipart import MIMEMultipart
            from email.mime.text import MIMEText
            from email.mime.base import MIMEBase
            from email import encoders

            email_config = self.config['notifications']['email']

            # Create message
            msg = MIMEMultipart()
            msg['From'] = email_config['sender_email']
            msg['To'] = email_config['recipient']
            msg['Subject'] = f"Review Monitoring Report - {datetime.now().strftime('%Y-%m-%d')}"

            # Read summary
            with open(summary_path, 'r', encoding='utf-8') as f:
                summary_content = f.read()

            # Email body
            body = f"""
Automated Review Monitoring Report

Run ID: {self.timestamp}
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

Please find the executive summary below and detailed reports attached.

{summary_content}

---
This is an automated email from your Review Monitoring System.
            """

            msg.attach(MIMEText(body, 'plain'))

            # Attach summary file
            with open(summary_path, 'rb') as attachment:
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(attachment.read())
                encoders.encode_base64(part)
                part.add_header('Content-Disposition', f'attachment; filename=EXECUTIVE_SUMMARY.txt')
                msg.attach(part)

            # Send email
            server = smtplib.SMTP(email_config['smtp_server'], email_config['smtp_port'])
            server.starttls()
            server.login(email_config['sender_email'], email_config['sender_password'])
            server.send_message(msg)
            server.quit()

            print(f"✓ Email sent to {email_config['recipient']}")

        except Exception as e:
            print(f"✗ Failed to send email: {str(e)}")

    def cleanup_old_reports(self):
        """Remove old reports based on retention policy"""
        if not self.config['storage']['keep_history']:
            return

        max_days = self.config['storage']['max_history_days']
        base_dir = self.config['storage']['base_dir']

        if not os.path.exists(base_dir):
            return

        print(f"\nCleaning up reports older than {max_days} days...")

        current_time = datetime.now()
        removed_count = 0

        for item in os.listdir(base_dir):
            item_path = os.path.join(base_dir, item)
            if os.path.isdir(item_path) and item.startswith('run_'):
                # Get creation time
                created_time = datetime.fromtimestamp(os.path.getctime(item_path))
                age_days = (current_time - created_time).days

                if age_days > max_days:
                    import shutil
                    shutil.rmtree(item_path)
                    removed_count += 1
                    print(f"  Removed: {item} (age: {age_days} days)")

        if removed_count == 0:
            print("  No old reports to remove")
        else:
            print(f"✓ Removed {removed_count} old report(s)")

    def run(self):
        """Execute full automated monitoring workflow"""
        print("\n" + "="*70)
        print("AUTOMATED REVIEW MONITORING SYSTEM")
        print("="*70)
        print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Run ID: {self.timestamp}\n")

        try:
            # Create run directory
            run_dir = self.create_run_directory()
            print(f"✓ Created run directory: {run_dir}")

            # Step 1: Scrape reviews
            scrape_results, review_files = self.scrape_reviews(run_dir)

            # Step 2: Analyze sentiment
            analyses = self.analyze_reviews(run_dir, review_files)

            # Step 3: Generate executive summary
            summary_path = self.generate_executive_summary(run_dir, analyses)

            # Step 4: Send notifications (if enabled)
            self.send_notification(run_dir, summary_path)

            # Cleanup old reports
            self.cleanup_old_reports()

            print("\n" + "="*70)
            print("✓ MONITORING RUN COMPLETED SUCCESSFULLY")
            print("="*70)
            print(f"Results saved to: {run_dir}")
            print(f"Executive summary: {summary_path}")

            return True

        except Exception as e:
            print(f"\n✗ ERROR: Monitoring run failed: {str(e)}")
            import traceback
            traceback.print_exc()
            return False


def main():
    """Main execution"""
    monitor = AutomatedReviewMonitor(config_path="monitor_config.json")
    success = monitor.run()

    # Exit with appropriate code
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
