# Complete Automation Guide for Review Monitoring

This guide explains how to automate your Google Play Store review monitoring system to run every 15 days without depending on your local machine.

## Table of Contents
1. [Local Automation (Mac/Linux)](#local-automation)
2. [Cloud Automation Options](#cloud-automation-options)
   - [Option A: GitHub Actions (Free, Recommended)](#option-a-github-actions)
   - [Option B: AWS Lambda](#option-b-aws-lambda)
   - [Option C: Google Cloud Platform](#option-c-google-cloud-platform)
   - [Option D: Heroku](#option-d-heroku)
3. [Email Notifications Setup](#email-notifications-setup)
4. [Comparison Table](#comparison-table)

---

## Local Automation

### Quick Setup (macOS/Linux)

If you want to run this on your laptop automatically every 15 days:

1. **Setup the cron job:**
   ```bash
   ./setup_cron.sh
   ```

2. **Verify it's installed:**
   ```bash
   crontab -l
   ```

3. **Test manually:**
   ```bash
   ./schedule_monitor.sh
   ```

**⚠️ Limitation:** Your laptop must be powered on and connected to the internet when the scheduled time arrives.

---

## Cloud Automation Options

For **truly independent automation** that doesn't depend on your local machine, use one of these cloud solutions:

---

## Option A: GitHub Actions (FREE & RECOMMENDED)

**Cost:** FREE (2,000 minutes/month)
**Best for:** Most users, easy setup, no credit card required
**Runs on:** GitHub's servers

### Setup Steps:

#### 1. Create GitHub Repository

```bash
# Initialize git in your project folder
cd /Users/mayankbharti
git init

# Create a GitHub repository (via GitHub.com)
# Then push your code:
git add .
git commit -m "Initial commit - Review monitoring system"
git remote add origin https://github.com/YOUR_USERNAME/review-monitor.git
git push -u origin main
```

#### 2. Create GitHub Actions Workflow

Create this file in your repo: `.github/workflows/automated_monitoring.yml`

```yaml
name: Automated Review Monitoring

on:
  schedule:
    # Runs at 2 AM UTC on the 1st and 16th of every month
    - cron: '0 2 1,16 * *'
  workflow_dispatch:  # Allows manual trigger

jobs:
  monitor-reviews:
    runs-on: ubuntu-latest

    steps:
    - name: Checkout code
      uses: actions/checkout@v3

    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.9'

    - name: Install dependencies
      run: |
        pip install google-play-scraper pandas

    - name: Run monitoring script
      run: |
        python automated_review_monitor.py

    - name: Upload results
      uses: actions/upload-artifact@v3
      with:
        name: monitoring-results-${{ github.run_number }}
        path: automated_reports/
        retention-days: 90

    - name: Send email notification
      if: always()
      uses: dawidd6/action-send-mail@v3
      with:
        server_address: smtp.gmail.com
        server_port: 587
        username: ${{ secrets.EMAIL_USERNAME }}
        password: ${{ secrets.EMAIL_PASSWORD }}
        subject: Review Monitoring Report - ${{ github.run_number }}
        to: ${{ secrets.RECIPIENT_EMAIL }}
        from: Review Monitor
        body: |
          Automated review monitoring completed.
          Check the artifacts for detailed reports.
        attachments: automated_reports/run_*/EXECUTIVE_SUMMARY.txt
```

#### 3. Add Secrets to GitHub

1. Go to your repository on GitHub
2. Click **Settings** → **Secrets and variables** → **Actions**
3. Add these secrets:
   - `EMAIL_USERNAME`: Your Gmail address
   - `EMAIL_PASSWORD`: Your Gmail App Password (see Email Setup below)
   - `RECIPIENT_EMAIL`: Where to send reports

#### 4. Test It

- Go to **Actions** tab in your GitHub repo
- Click on "Automated Review Monitoring"
- Click "Run workflow" to test manually

### Pros:
✅ Completely free (2,000 minutes/month)
✅ Easy to set up
✅ No credit card required
✅ Reliable infrastructure
✅ Can download reports from GitHub
✅ Version control included

### Cons:
❌ 6-hour maximum runtime (our script takes ~2 minutes, so not an issue)
❌ Results stored in GitHub (you need to download them)

---

## Option B: AWS Lambda

**Cost:** ~$0-5/month (first 1M requests free)
**Best for:** Professional deployments, integration with AWS services
**Runs on:** Amazon Web Services

### Setup Steps:

#### 1. Install AWS CLI and SAM CLI

```bash
# Install AWS CLI
brew install awscli

# Install SAM CLI
brew tap aws/tap
brew install aws-sam-cli

# Configure AWS credentials
aws configure
```

#### 2. Create Lambda Deployment Package

Create `lambda_function.py`:

```python
import json
from automated_review_monitor import AutomatedReviewMonitor

def lambda_handler(event, context):
    """AWS Lambda handler function"""
    monitor = AutomatedReviewMonitor(config_path="monitor_config.json")
    success = monitor.run()

    return {
        'statusCode': 200 if success else 500,
        'body': json.dumps({
            'message': 'Monitoring completed' if success else 'Monitoring failed'
        })
    }
```

Create `template.yaml`:

```yaml
AWSTemplateFormatVersion: '2010-09-09'
Transform: AWS::Serverless-2016-10-31

Resources:
  ReviewMonitorFunction:
    Type: AWS::Serverless::Function
    Properties:
      Handler: lambda_function.lambda_handler
      Runtime: python3.9
      Timeout: 900  # 15 minutes
      MemorySize: 512
      Events:
        Schedule:
          Type: Schedule
          Properties:
            Schedule: cron(0 2 1,16 * ? *)
            Description: Run every 15 days
      Environment:
        Variables:
          EMAIL_RECIPIENT: your-email@example.com
```

#### 3. Deploy to AWS

```bash
# Build
sam build

# Deploy
sam deploy --guided

# Follow the prompts to configure your deployment
```

#### 4. Set Up S3 for Report Storage

```bash
# Create S3 bucket
aws s3 mb s3://piramal-review-reports

# Update your automated_review_monitor.py to save to S3
# Add boto3 to requirements.txt
```

### Pros:
✅ Truly serverless (no server management)
✅ Very cheap (essentially free for this use case)
✅ Scales automatically
✅ Can integrate with other AWS services (S3, SES, etc.)

### Cons:
❌ Requires AWS account and credit card
❌ More complex setup
❌ Need to learn AWS basics

---

## Option C: Google Cloud Platform (Cloud Functions + Cloud Scheduler)

**Cost:** Free tier: 2M invocations/month
**Best for:** Google ecosystem users
**Runs on:** Google Cloud

### Setup Steps:

#### 1. Install gcloud CLI

```bash
# Install
brew install google-cloud-sdk

# Initialize
gcloud init
```

#### 2. Create Cloud Function

Create `main.py`:

```python
from automated_review_monitor import AutomatedReviewMonitor

def review_monitor(request):
    """Cloud Function entry point"""
    monitor = AutomatedReviewMonitor(config_path="monitor_config.json")
    success = monitor.run()
    return {'success': success}, 200 if success else 500
```

Create `requirements.txt`:

```
google-play-scraper==1.2.7
pandas>=2.0.0
google-cloud-storage
```

#### 3. Deploy

```bash
# Deploy function
gcloud functions deploy review-monitor \
  --runtime python39 \
  --trigger-http \
  --entry-point review_monitor \
  --timeout 540s \
  --memory 512MB

# Create Cloud Scheduler job
gcloud scheduler jobs create http review-monitor-job \
  --schedule="0 2 1,16 * *" \
  --uri="YOUR_CLOUD_FUNCTION_URL" \
  --http-method=GET
```

### Pros:
✅ Generous free tier
✅ Good integration with Google services
✅ Easy to use if familiar with Google Cloud

### Cons:
❌ Requires Google Cloud account and credit card
❌ Some learning curve

---

## Option D: Heroku (Simple but Paid)

**Cost:** $7/month (Eco Dyno)
**Best for:** Simple deployment, minimal configuration
**Runs on:** Heroku's platform

### Setup Steps:

#### 1. Install Heroku CLI

```bash
brew tap heroku/brew && brew install heroku
heroku login
```

#### 2. Create Heroku App

```bash
# Create app
heroku create piramal-review-monitor

# Add buildpack
heroku buildpacks:set heroku/python
```

#### 3. Create Required Files

`Procfile`:
```
worker: python automated_review_monitor.py
```

`runtime.txt`:
```
python-3.9.16
```

`requirements.txt`:
```
google-play-scraper==1.2.7
pandas>=2.0.0
APScheduler==3.10.1
```

#### 4. Add Scheduler

```python
# Create scheduler.py
from apscheduler.schedulers.blocking import BlockingScheduler
from automated_review_monitor import AutomatedReviewMonitor

scheduler = BlockingScheduler()

@scheduler.scheduled_job('cron', day='1,16', hour=2)
def scheduled_job():
    monitor = AutomatedReviewMonitor()
    monitor.run()

scheduler.start()
```

#### 5. Deploy

```bash
git push heroku main
heroku ps:scale worker=1
```

### Pros:
✅ Very simple setup
✅ Easy to manage
✅ Good documentation

### Cons:
❌ Costs $7/month minimum
❌ Less flexible than AWS/GCP

---

## Email Notifications Setup

To receive email reports automatically:

### Using Gmail (Recommended)

1. **Enable 2-Factor Authentication** on your Gmail account
2. **Generate App Password:**
   - Go to: https://myaccount.google.com/apppasswords
   - Select "Mail" and "Other (Custom name)"
   - Name it "Review Monitor"
   - Copy the 16-character password

3. **Update monitor_config.json:**

```json
{
  "notifications": {
    "enabled": true,
    "email": {
      "recipient": "your-email@gmail.com",
      "smtp_server": "smtp.gmail.com",
      "smtp_port": 587,
      "sender_email": "your-email@gmail.com",
      "sender_password": "YOUR_16_CHAR_APP_PASSWORD"
    }
  }
}
```

### Using Other Email Services

#### Outlook/Office365:
```json
"smtp_server": "smtp.office365.com",
"smtp_port": 587
```

#### Yahoo:
```json
"smtp_server": "smtp.mail.yahoo.com",
"smtp_port": 587
```

---

## Comparison Table

| Solution | Cost/Month | Setup Difficulty | Reliability | Best For |
|----------|-----------|------------------|-------------|----------|
| **GitHub Actions** | **FREE** | ⭐⭐ Easy | ⭐⭐⭐⭐⭐ Excellent | **Most users (RECOMMENDED)** |
| **Local Cron** | FREE | ⭐ Very Easy | ⭐⭐ Fair | Testing only |
| **AWS Lambda** | $0-5 | ⭐⭐⭐⭐ Complex | ⭐⭐⭐⭐⭐ Excellent | Professional/Enterprise |
| **Google Cloud** | $0-5 | ⭐⭐⭐ Moderate | ⭐⭐⭐⭐⭐ Excellent | Google ecosystem users |
| **Heroku** | $7 | ⭐⭐ Easy | ⭐⭐⭐⭐ Good | Simple paid solution |

---

## My Recommendation for You

Based on your requirements (automated, every 15 days, not dependent on local machine), I recommend:

### 🥇 **Best Option: GitHub Actions**

**Why?**
- ✅ Completely FREE
- ✅ No credit card required
- ✅ Easy to set up (30 minutes)
- ✅ Reliable and maintained by GitHub
- ✅ Built-in storage for reports (90 days)
- ✅ Email notifications included
- ✅ Can manually trigger anytime
- ✅ Version control for your scripts

**Setup Time:** 30 minutes
**Monthly Cost:** $0
**Maintenance:** None

---

## Quick Start Commands

### For Local Testing:
```bash
# Test the automation script
python3 automated_review_monitor.py

# Setup local cron (requires your laptop to be on)
./setup_cron.sh
```

### For GitHub Actions (Recommended):
```bash
# 1. Create GitHub repo
git init
git add .
git commit -m "Review monitoring system"

# 2. Push to GitHub (create repo on github.com first)
git remote add origin https://github.com/YOUR_USERNAME/review-monitor.git
git push -u origin main

# 3. Add the .github/workflows/automated_monitoring.yml file
# 4. Add secrets in GitHub Settings
# 5. Test via Actions tab
```

---

## Support and Troubleshooting

### Common Issues:

**1. "Module not found" error:**
```bash
pip install google-play-scraper pandas
```

**2. Email not sending:**
- Check Gmail App Password is correct
- Verify 2FA is enabled
- Check spam folder

**3. GitHub Actions failing:**
- Check secrets are set correctly
- View logs in Actions tab
- Verify workflow file syntax

---

## Next Steps

1. ✅ Test locally first: `python3 automated_review_monitor.py`
2. ✅ Set up email notifications
3. ✅ Choose your automation platform (recommend GitHub Actions)
4. ✅ Deploy and test
5. ✅ Wait for first automated run!

---

**Questions?** Let me know which platform you'd like to use and I can provide more detailed setup instructions!
