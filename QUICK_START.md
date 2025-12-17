# Quick Start: Automated Review Monitoring

This is your **5-minute quick start guide** to get automated review monitoring running on GitHub Actions (FREE and doesn't require your laptop).

## What You'll Get

✅ Automatic scraping every 15 days (1st and 16th of each month)
✅ Sentiment analysis on all reviews
✅ Email reports sent to your inbox
✅ No laptop dependency - runs in the cloud
✅ 100% FREE (no credit card needed)

---

## Step 1: Test Locally (2 minutes)

First, make sure everything works on your machine:

```bash
# Test the automation script
python3 automated_review_monitor.py
```

You should see:
- ✓ Reviews scraped
- ✓ Sentiment analysis completed
- ✓ Reports generated in `automated_reports/` folder

---

## Step 2: Create GitHub Account (1 minute)

If you don't have one: https://github.com/signup

---

## Step 3: Create GitHub Repository (3 minutes)

### Option A: Using GitHub Website (Easier)

1. Go to https://github.com/new
2. Repository name: `piramal-review-monitor`
3. Make it **Private** (recommended for business data)
4. Click "Create repository"

5. Upload your files:
   - Click "uploading an existing file"
   - Drag and drop all your Python files
   - Click "Commit changes"

### Option B: Using Command Line

```bash
cd /Users/mayankbharti

# Initialize git (if not already)
git init

# Add all files
git add playstore_review_scraper.py sentiment_analyzer.py automated_review_monitor.py monitor_config.json .github/

# Commit
git commit -m "Initial commit - Review monitoring system"

# Create repo on GitHub, then:
git remote add origin https://github.com/YOUR_USERNAME/piramal-review-monitor.git
git branch -M main
git push -u origin main
```

---

## Step 4: Set Up Email (5 minutes)

### Get Gmail App Password

1. Go to: https://myaccount.google.com/security
2. Enable **2-Step Verification** (if not already enabled)
3. Go to: https://myaccount.google.com/apppasswords
4. Select:
   - App: "Mail"
   - Device: "Other" → Type: "Review Monitor"
5. Click "Generate"
6. **Copy the 16-character password** (you'll need it in Step 5)

---

## Step 5: Add Secrets to GitHub (2 minutes)

1. Go to your GitHub repository
2. Click **Settings** → **Secrets and variables** → **Actions**
3. Click **"New repository secret"**
4. Add these THREE secrets:

| Name | Value | Example |
|------|-------|---------|
| `EMAIL_USERNAME` | Your Gmail address | `yourname@gmail.com` |
| `EMAIL_PASSWORD` | The 16-char app password from Step 4 | `abcd efgh ijkl mnop` |
| `RECIPIENT_EMAIL` | Where to send reports | `yourname@gmail.com` |

---

## Step 6: Test Manual Run (1 minute)

1. Go to your repository on GitHub
2. Click **Actions** tab
3. Click **"Automated Review Monitoring"** (left sidebar)
4. Click **"Run workflow"** dropdown (right side)
5. Click green **"Run workflow"** button

Wait 2-3 minutes and check:
- ✅ Green checkmark = Success!
- 📧 You should receive an email with the report
- 📊 Download the artifacts to see detailed results

---

## Step 7: Verify Schedule (30 seconds)

Your monitoring is now automated! It will run:
- 🗓️ **1st of each month** at 2 AM UTC
- 🗓️ **16th of each month** at 2 AM UTC

To verify:
1. Go to **Actions** tab
2. Click **"Automated Review Monitoring"**
3. You'll see "This workflow has a workflow_dispatch event trigger" - means it's scheduled!

---

## Done! 🎉

Your automated system is now running. You'll receive:
- Email reports every 15 days
- Reports stored on GitHub for 90 days
- Automatic alerts if something fails

---

## Useful Commands

### View Scheduled Runs
```bash
# On GitHub: Actions tab → Automated Review Monitoring
```

### Manual Trigger
```bash
# On GitHub: Actions → Run workflow
```

### Check Email Setup
Edit [monitor_config.json](monitor_config.json) and set `"enabled": true`

### Change Schedule
Edit [.github/workflows/automated_monitoring.yml](.github/workflows/automated_monitoring.yml)

Current schedule: `cron: '0 2 1,16 * *'`
- Change to weekly: `cron: '0 2 * * 0'` (every Sunday)
- Change to monthly: `cron: '0 2 1 * *'` (1st of month)

---

## Troubleshooting

### ❌ "Authentication failed" error
- Double-check your `EMAIL_PASSWORD` secret
- Make sure you used the App Password, not your regular Gmail password
- Verify 2-Step Verification is enabled

### ❌ Workflow not running automatically
- Wait until the scheduled time (1st or 16th at 2 AM UTC)
- Manually trigger it to test
- Check Actions tab for any errors

### ❌ No email received
- Check spam folder
- Verify secrets are set correctly
- Check workflow logs in Actions tab

### ❌ Import errors
- Make sure all files are uploaded to GitHub
- Check that file names match exactly

---

## What Happens Next?

Every 15 days, GitHub Actions will automatically:

1. 🤖 **Scrape** 1,000 latest reviews from Piramal Finance app
2. 🧠 **Analyze** sentiment (Positive/Negative/Neutral)
3. 🔍 **Identify** common issues (payment, login, customer service, etc.)
4. 📊 **Generate** executive summary with insights
5. 📧 **Email** you the report
6. 💾 **Store** detailed reports on GitHub for 90 days

---

## Cost Breakdown

| Service | Cost |
|---------|------|
| GitHub Actions | FREE (2,000 min/month) |
| Email (Gmail) | FREE |
| Storage | FREE (90 days) |
| **TOTAL** | **$0.00/month** |

---

## Advanced: Accessing Reports

### Download from GitHub:
1. Go to **Actions** tab
2. Click on any completed workflow run
3. Scroll to **Artifacts** section
4. Download `monitoring-results-XXX.zip`

### Via Email:
- Executive summary attached to each email
- Click GitHub link in email for full details

---

## Need Help?

Common questions:

**Q: Can I change the schedule?**
A: Yes! Edit the cron schedule in `.github/workflows/automated_monitoring.yml`

**Q: Can I scrape more/fewer reviews?**
A: Yes! Edit `"reviews_per_app"` in `monitor_config.json`

**Q: Can I add more apps?**
A: Yes! Add more apps to the `"apps"` section in `monitor_config.json`

**Q: Can I use this for competitors' apps?**
A: Technically yes, but ethically it's best for your own apps. Use responsibly.

---

## Summary

You now have a **professional-grade, automated review monitoring system** that:
- ✅ Runs automatically every 15 days
- ✅ Doesn't depend on your laptop
- ✅ Costs $0
- ✅ Sends email reports
- ✅ Stores historical data
- ✅ Identifies issues automatically

**Total setup time: ~15 minutes**
**Monthly cost: $0**
**Maintenance required: None**

Enjoy your automated review monitoring! 🚀
