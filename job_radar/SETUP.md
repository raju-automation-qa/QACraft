QACraft Job Radar — Setup Guide
=====================================
Step 1 — Install Python (if not installed)
Download from: https://python.org/downloads Make sure to check “Add Python to PATH”
during install
Step 2 — Install Required Libraries
Open terminal/command prompt and run:
pip install requests beautifulsoup4 schedule
Step 3 — Generate Gmail App Password
(IMPORTANT — do NOT use your regular Gmail password)
1. Go to: myaccount.google.com
2. Click “Security” → “2-Step Verification” (enable if not done)
3. Go back to Security → “App passwords”
4. Select app: Mail | Select device: Windows Computer
5. Click Generate → Copy the 16-character password
Step 4 — Fill in Your Config
Open qa_job_scraper.py and update these lines:
"sender_email":    "your_qacraftgmail@gmail.com",
"sender_password": "xxxx xxxx xxxx xxxx",   # App password here
"recipient_email": "your_qacraftgmail@gmail.com",
Step 5 — Test It Right Now
Run this command to test immediately (don’t wait for Friday):
python qa_job_scraper.py --now
Check your QACraft Gmail inbox — report should arrive in 2-3 minutes!
Step 6 — Run the Scheduler (Every Friday Auto)
Once test works, run this to keep it running:
python qa_job_scraper.py
Leave this terminal window open. It will automatically send every Friday at 9:00 PM.
Step 7 — Run in Background (Optional - Advanced)
So you don’t need to keep terminal open:
Windows:
pythonw qa_job_scraper.py
Mac/Linux:
nohup python qa_job_scraper.py &
 How to Use the Report for Your Short
Every Saturday morning you’ll have the report in your inbox. Use this as your Short script:
“This week I found [X] QA Automation jobs across [Y] top MNCs in India — here are the top
3 you should apply to right now…”
Then show screen recording of top 3 job listings = 60 sec Short done!
 Troubleshooting
Problem: No jobs found Fix: Sites may have updated their HTML. Run –now and check
terminal output.
Problem: Email not sending Fix: Double check App Password. Make sure 2FA is enabled on
Gmail.
Problem: Getting blocked Fix: Increase sleep timers in the script (change 3.0 to 5.0 etc.)
 Files
qa_job_scraper.py → Main script
SETUP.md → This file