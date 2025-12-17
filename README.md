# Piramal Finance - Automated Review Monitoring System

A complete, production-ready system for automatically scraping and analyzing Google Play Store reviews with sentiment analysis, issue detection, and automated reporting.

## 🎯 What This Does

- **Scrapes** Google Play Store reviews from your apps
- **Analyzes** sentiment (Positive/Negative/Neutral/Mixed)
- **Identifies** common issues automatically
- **Generates** executive summaries and detailed reports
- **Emails** reports to you automatically
- **Runs** every 15 days without your intervention
- **Stores** 90 days of historical data

## 📁 Project Structure

```
.
├── playstore_review_scraper.py      # Core scraping functionality
├── sentiment_analyzer.py             # Sentiment analysis engine
├── automated_review_monitor.py      # Automation orchestrator
├── monitor_config.json              # Configuration file
├── schedule_monitor.sh              # Local scheduler script
├── setup_cron.sh                    # Cron setup for local automation
├── .github/
│   └── workflows/
│       └── automated_monitoring.yml # GitHub Actions workflow
├── QUICK_START.md                   # 5-minute setup guide
├── AUTOMATION_GUIDE.md              # Complete automation guide
└── README.md                        # This file
```

## 🚀 Quick Start

### Option 1: Manual Run (Test First)

```bash
# Install dependencies
pip3 install google-play-scraper pandas

# Run once manually
python3 automated_review_monitor.py
```

Results will be in `automated_reports/run_YYYYMMDD_HHMMSS/`

### Option 2: Automated (GitHub Actions - Recommended)

**See [QUICK_START.md](QUICK_START.md) for detailed 5-minute setup guide**

Summary:
1. Create GitHub repository
2. Upload your code
3. Add email secrets
4. Done! Runs every 15 days automatically

### Option 3: Local Automation (Mac/Linux)

```bash
# Setup cron job (laptop must be on)
./setup_cron.sh

# Verify
crontab -l
```

## 📊 Sample Output

### Executive Summary
```
AUTOMATED REVIEW MONITORING - EXECUTIVE SUMMARY
================================================================
Report Generated: 2025-12-18 00:09:48
Run ID: 20251218_000948

APP: Piramal Finance - Loans & More
--------------------------------------------------------------------

KEY METRICS:
  Average Rating: 3.14/5.0
  Total Reviews: 1000
  Developer Reply Rate: 94.3%

ALERT STATUS:
  ⚠️  WARNING: Average rating (3.14) is below threshold (3.0)
  ⚠️  WARNING: Negative reviews (45.3%) exceed threshold (50%)

SENTIMENT BREAKDOWN:
  Positive: 531 (53.1%)
  Negative: 453 (45.3%)
  Neutral: 8 (0.8%)

TOP 3 ISSUES:
  1. Payment Issues: 70 mentions (15.5%)
  2. Interest Rates: 48 mentions (10.6%)
  3. Customer Service: 42 mentions (9.3%)

RECOMMENDATIONS:
  • Monitor negative feedback closely
  • Continue addressing user concerns
```

## 🎨 Features

### Core Features
- ✅ **Multi-app Support** - Monitor multiple apps simultaneously
- ✅ **Sentiment Analysis** - Automatic classification of review sentiment
- ✅ **Issue Detection** - Identifies 10+ common issue types
- ✅ **Keyword Extraction** - Top words in positive vs negative reviews
- ✅ **Trend Analysis** - Track changes over time
- ✅ **Alert System** - Notifications when metrics cross thresholds

### Automation Features
- ✅ **Scheduled Runs** - Every 15 days (configurable)
- ✅ **Email Reports** - Automatic delivery to your inbox
- ✅ **Cloud Execution** - Runs without your laptop (GitHub Actions)
- ✅ **Historical Data** - Keeps 90 days of reports
- ✅ **Manual Triggers** - Run anytime on-demand

### Output Formats
- 📄 **CSV** - Enhanced reviews with sentiment scores
- 📊 **JSON** - Structured data for further analysis
- 📝 **TXT** - Human-readable reports
- 📧 **Email** - Executive summaries

## ⚙️ Configuration

Edit [monitor_config.json](monitor_config.json):

```json
{
  "apps": {
    "Piramal Finance - Loans & More": "com.piramal.app.pchf"
  },
  "scraping_settings": {
    "country": "us",
    "language": "en",
    "reviews_per_app": 1000
  },
  "notifications": {
    "enabled": true,
    "email": {
      "recipient": "your-email@example.com",
      "smtp_server": "smtp.gmail.com",
      "smtp_port": 587,
      "sender_email": "your-gmail@gmail.com",
      "sender_password": "your-app-password"
    }
  },
  "alerts": {
    "rating_threshold": 3.0,
    "negative_review_threshold": 50
  }
}
```

## 📧 Email Setup

### Gmail (Recommended)

1. Enable 2-Factor Authentication: https://myaccount.google.com/security
2. Generate App Password: https://myaccount.google.com/apppasswords
3. Update `monitor_config.json` with credentials

See [AUTOMATION_GUIDE.md](AUTOMATION_GUIDE.md#email-notifications-setup) for other email providers.

## 🤖 Automation Options

| Option | Cost | Complexity | Best For |
|--------|------|------------|----------|
| **GitHub Actions** | **FREE** | Easy | **Everyone (Recommended)** |
| Local Cron | FREE | Very Easy | Testing only |
| AWS Lambda | $0-5/mo | Complex | Enterprise |
| Google Cloud | $0-5/mo | Moderate | GCP users |
| Heroku | $7/mo | Easy | Paid simplicity |

**See [AUTOMATION_GUIDE.md](AUTOMATION_GUIDE.md) for detailed comparison and setup instructions.**

## 📈 Issue Detection

Automatically detects and reports:

- 💳 Payment Issues
- 💰 Interest Rate Complaints
- 📞 Customer Service Problems
- ❌ Loan Rejections
- 🔐 Login/Authentication Issues
- 🐛 App Crashes
- 🎨 UI/UX Problems
- 📄 Document Upload Issues
- 🐌 Performance Problems
- 🔄 Update Issues

## 🔧 Advanced Usage

### Add More Apps

```json
{
  "apps": {
    "Piramal Finance - Loans & More": "com.piramal.app.pchf",
    "Piramal Arya": "com.arya.piramal",
    "Piramal Sales Central": "com.piramal.app.sc"
  }
}
```

### Change Schedule

Edit `.github/workflows/automated_monitoring.yml`:

```yaml
schedule:
  - cron: '0 2 1,16 * *'  # Current: 1st and 16th
  # - cron: '0 2 * * 0'   # Weekly: Every Sunday
  # - cron: '0 2 1 * *'   # Monthly: 1st of month
```

### Scrape Different Countries

```json
{
  "scraping_settings": {
    "country": "in",  # India
    "language": "hi"  # Hindi
  }
}
```

### Custom Alerts

```json
{
  "alerts": {
    "rating_threshold": 3.5,
    "negative_review_threshold": 40
  }
}
```

## 📊 Data Analysis

All results are saved in structured formats for further analysis:

### Python/Pandas
```python
import pandas as pd

# Load analyzed reviews
df = pd.read_csv('automated_reports/run_*/analysis/analyzed_reviews_*.csv')

# Filter negative reviews
negative = df[df['sentiment'] == 'Negative']

# Most common complaints
print(negative['review_text'].value_counts().head(10))
```

### Excel/Google Sheets
Open any CSV file directly for manual analysis

### JSON Processing
```python
import json

with open('automated_reports/run_*/analysis/insights_*.json') as f:
    insights = json.load(f)

print(f"Average Rating: {insights['overview']['average_rating']}")
```

## 🐛 Troubleshooting

### "No module named 'google_play_scraper'"
```bash
pip3 install google-play-scraper pandas
```

### "Authentication failed" (Email)
- Use Gmail App Password, not regular password
- Enable 2-Factor Authentication first
- Check secrets in GitHub Settings

### "Package not found" (Scraping)
- Verify app ID is correct
- Check app is available in specified country
- Try with `country: "us"` first

### GitHub Actions not running
- Check cron syntax in workflow file
- Manually trigger from Actions tab
- Verify workflow file is in `.github/workflows/`

## 📚 Documentation

- **[QUICK_START.md](QUICK_START.md)** - 5-minute setup guide for GitHub Actions
- **[AUTOMATION_GUIDE.md](AUTOMATION_GUIDE.md)** - Complete guide to all automation options
- **[README_SCRAPER.md](README_SCRAPER.md)** - Detailed scraper documentation

## 🔒 Privacy & Ethics

- ✅ Only scrape reviews for apps you own or have permission to monitor
- ✅ Respect Google's Terms of Service
- ✅ Don't scrape too frequently (our default: every 15 days)
- ✅ Use data responsibly and ethically
- ✅ Keep customer data private and secure

## 💰 Cost Analysis

### GitHub Actions (Recommended)
- **Free tier:** 2,000 minutes/month
- **Usage per run:** ~2-3 minutes
- **Runs per month:** 2 (every 15 days)
- **Total cost:** $0.00/month ✅

### Data Storage
- GitHub Actions artifacts: FREE (90 days)
- Email storage: FREE (your inbox)

## 🎯 Real-World Usage

This system has been designed for:
- Product managers monitoring user feedback
- Customer success teams tracking satisfaction
- Development teams identifying bugs and issues
- Marketing teams understanding customer sentiment
- Executives needing high-level insights

## 🤝 Contributing

This is a private project for Piramal Finance. For modifications:

1. Test locally first: `python3 automated_review_monitor.py`
2. Update configuration in `monitor_config.json`
3. Commit changes: `git commit -am "Description"`
4. Push to GitHub: `git push`

## 📝 License

Proprietary - For Piramal Finance internal use only

## 🆘 Support

For questions or issues:
1. Check [QUICK_START.md](QUICK_START.md)
2. Review [AUTOMATION_GUIDE.md](AUTOMATION_GUIDE.md)
3. Check GitHub Actions logs (if using GitHub)
4. Review `monitor_execution.log` (if using local cron)

## ✨ Features Roadmap

Future enhancements:
- [ ] Dashboard with charts and visualizations
- [ ] Comparison with competitor apps
- [ ] Response time tracking
- [ ] Review response suggestions (AI-powered)
- [ ] Slack/Teams notifications
- [ ] Multi-language support
- [ ] Historical trend analysis
- [ ] Custom report templates

---

**Built with ❤️ for Piramal Finance**

*Last updated: December 2025*
