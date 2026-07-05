import requests
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import datetime
import time
# ─────────────────────────────────────────────
# CONFIGURATION — Fill these in
# ─────────────────────────────────────────────
CONFIG = {
    "sender_email":  "qacraftofficial@gmail.com",
    "sender_password": "elbv dpxq tmyg nolq",
    "recipient_email": "maipadaraju143@gmail.com",
    # Your RapidAPI Key
    "rapidapi_key": "f25f735a17mshfae5355e13b197ap1760c7jsnb8d46c2df9e7",
    "job_keywords": [
        "QA Automation Engineer India",
        "SDET India",
        "Test Automation Engineer India",
        "QA Engineer India",
        "Selenium Automation India",
        "Playwright Automation India",
    ],
    "target_companies": [
        "Accenture", "Infosys", "TCS", "Wipro", "Cognizant",
        "Capgemini", "IBM", "HCL", "Tech Mahindra", "Mphasis",
        "LTIMindtree", "Hexaware", "Persistent", "Zensar",
        "Amazon", "Microsoft", "Google", "Apple", "Salesforce",
        "SAP", "Oracle", "Cisco", "Dell", "HP", "Deloitte",
        "PwC", "EY", "KPMG", "Thoughtworks", "GlobalLogic",
        "Publicis Sapient", "Nagarro", "Birlasoft", "Nisum"
    ],
}
# ─────────────────────────────────────────────
# HELPER FUNCTIONS
# ─────────────────────────────────────────────
def is_target_company(company_name):
    if not company_name:
        return False
    company_lower = company_name.lower()
    return any(target.lower() in company_lower for target in CONFIG["target_companies"])
def deduplicate_jobs(jobs):
    seen = set()
    unique = []
    for job in jobs:
        key = f"{job['title'].lower()}_{job['company'].lower()}"
        if key not in seen:
            seen.add(key)
            unique.append(job)
    return unique
def group_by_company(jobs):
    grouped = {}
    for job in jobs:
        company = job["company"]
        if company not in grouped:
            grouped[company] = []
        grouped[company].append(job)
    return dict(sorted(grouped.items()))
# ─────────────────────────────────────────────
# JSEARCH API — Fetch Jobs
# ─────────────────────────────────────────────
def fetch_jobs_jsearch(keyword, max_results=50):
    jobs = []
    try:
        url = "https://jsearch.p.rapidapi.com/search"
        querystring = {
            "query": keyword,
            "page": "1",
            "num_pages": "1",
            "country": "in",
            "date_posted": "week",
        }
        headers = {
            "X-RapidAPI-Key": CONFIG["rapidapi_key"],
            "X-RapidAPI-Host": "jsearch.p.rapidapi.com"
        }
        response = requests.get(url, headers=headers, params=querystring, timeout=15)
        data = response.json()
        job_list = data.get("data", [])
        print(f"→ JSearch returned {len(job_list)} raw results")
        for job in job_list:
            try:
                title = job.get("job_title", "N/A")
                company = job.get("employer_name", "N/A")
                location = job.get("job_city", "") or job.get("job_country", "India")
                employment_type = job.get("job_employment_type", "Full Time")
                experience = job.get("job_required_experience", {})
                exp_text = f"{experience.get('required_experience_in_months', 0) // 12} years" if experience else "See listing"
                link = job.get("job_apply_link", "#")
                posted = job.get("job_posted_at_datetime_utc", "")[:10] if job.get("job_posted_at_datetime_utc") else "Recent"
                # Include ALL companies or only target MNCs
                jobs.append({
                    "title": title,
                    "company": company,
                    "location": location,
                    "experience": exp_text,
                    "employment_type": employment_type,
                    "link": link,
                    "posted": posted,
                    "source": "JSearch",
                    "is_mnc": is_target_company(company),
                })
            except Exception as e:
                continue
        time.sleep(1.5)
    except Exception as e:
        print(f"[JSearch] Error for '{keyword}': {e}")
    return jobs
# ─────────────────────────────────────────────
# EMAIL BUILDER
# ─────────────────────────────────────────────
def build_email_html(all_jobs, week_str):
    # Separate MNC and other jobs
    mnc_jobs = [j for j in all_jobs if j.get("is_mnc")]
    other_jobs = [j for j in all_jobs if not j.get("is_mnc")]
    total = len(all_jobs)
    grouped_mnc = group_by_company(mnc_jobs)
    def build_job_row(job):
        return f"""
        <tr>
            <td style="padding:10px 12px;border-bottom:1px solid #f0f0f0;font-size:14px;color:#1a1a2e;font-weight:500;">{job['title']}</td>
            <td style="padding:10px 12px;border-bottom:1px solid #f0f0f0;font-size:12px;color:#555;">{job['company']}</td>
            <td style="padding:10px 12px;border-bottom:1px solid #f0f0f0;font-size:12px;color:#555;">{job['location']}</td>         
            <td style="padding:10px 12px;border-bottom:1px solid #f0f0f0;font-size:12px;color:#555;">{job['experience']}</td>
            <td style="padding:10px 12px;border-bottom:1px solid #f0f0f0;font-size:11px;color:#888;">{job['posted']}</td>
            <td style="padding:10px 12px;border-bottom:1px solid #f0f0f0;">
                <a href="{job['link']}" style="color:#00b894;font-size:13px;text-decoration:none;font-weight:600;">Apply 
            </td>
        </tr>"""
    def build_table_header():
        return """
        <tr style="background:#f8f9fa;">
            <th style="padding:10px 12px;text-align:left;font-size:11px;color:#888;font-weight:600;">ROLE</th>
            <th style="padding:10px 12px;text-align:left;font-size:11px;color:#888;font-weight:600;">COMPANY</th>
            <th style="padding:10px 12px;text-align:left;font-size:11px;color:#888;font-weight:600;">LOCATION</th>
            <th style="padding:10px 12px;text-align:left;font-size:11px;color:#888;font-weight:600;">EXPERIENCE</th>
            <th style="padding:10px 12px;text-align:left;font-size:11px;color:#888;font-weight:600;">POSTED</th>
            <th style="padding:10px 12px;text-align:left;font-size:11px;color:#888;font-weight:600;">LINK</th>
        </tr>"""
    # MNC company blocks
    mnc_blocks = ""
    for company, jobs in grouped_mnc.items():
        rows = "".join([build_job_row(j) for j in jobs])
        mnc_blocks += f"""
        <div style="margin-bottom:24px;">
            <div style="background:#1a1a2e;color:white;padding:12px 16px;border-radius:8px 8px 0 0;font-size:15px;font-weight:700;">
 {company}
                <span style="font-weight:400;font-size:12px;opacity:0.7;margin-left:8px;">({len(jobs)} opening{'s' if len(jobs)>1 else ''})</span>
            </div>
            <table width="100%" cellpadding="0" cellspacing="0"
                style="border-collapse:collapse;background:white;border:1px solid #eee;border-top:none;border-radius:0 0 8px 8px;">
                <thead>{build_table_header()}</thead>
                <tbody>{rows}</tbody>
            </table>
        </div>"""
    # Other jobs block
    other_rows = "".join([build_job_row(j) for j in other_jobs])
    other_block = f"""
    <div style="margin-bottom:24px;">
        <div style="background:#6c5ce7;color:white;padding:12px 16px;border-radius:8px 8px 0 0;font-size:15px;font-weight:700;">
 Other QA Openings
            <span style="font-weight:400;font-size:12px;opacity:0.7;margin-left:8px;">({len(other_jobs)} jobs)</span>
        </div>
        <table width="100%" cellpadding="0" cellspacing="0"
            style="border-collapse:collapse;background:white;border:1px solid #eee;border-top:none;border-radius:0 0 8px 8px;">
            <thead>{build_table_header()}</thead>
            <tbody>{other_rows}</tbody>
        </table>
    </div>""" if other_jobs else ""
    html = f"""<!DOCTYPE html>
<html><head><meta charset="UTF-8"></head>
<body style="margin:0;padding:0;background:#f4f6fb;font-family:Arial,sans-serif;">
<div style="max-width:820px;margin:0 auto;padding:24px 16px;">
    <!-- Header -->
    <div style="background:linear-gradient(135deg,#1a1a2e,#16213e);border-radius:16px;padding:32px;margin-bottom:24px;text-align:center;">
        <div style="font-size:11px;color:#00b894;letter-spacing:3px;text-transform:uppercase;margin-bottom:8px;">Weekly Job Report</div>
        <h1 style="color:white;margin:0;font-size:26px;font-weight:800;">QACraft Job Radar 
        <p style="color:#a0a0b0;margin:10px 0 0;font-size:14px;">{week_str}</p>
    </div>
    <!-- Stats -->
    <table width="100%" cellpadding="0" cellspacing="0" style="margin-bottom:24px;">
        <tr>
            <td width="33%" style="padding-right:8px;">
                <div style="background:white;border-radius:12px;padding:20px;text-align:center;border:1px solid #eee;">
                    <div style="font-size:30px;font-weight:800;color:#1a1a2e;">{total}</div>
                    <div style="font-size:12px;color:#888;margin-top:4px;">Total Jobs Found</div>
                </div>
            </td>
            <td width="33%" style="padding:0 4px;">
                <div style="background:white;border-radius:12px;padding:20px;text-align:center;border:1px solid #eee;">
                    <div style="font-size:30px;font-weight:800;color:#00b894;">{len(mnc_jobs)}</div>
                    <div style="font-size:12px;color:#888;margin-top:4px;">MNC Jobs</div>
                </div>
            </td>
            <td width="33%" style="padding-left:8px;">
                <div style="background:white;border-radius:12px;padding:20px;text-align:center;border:1px solid #eee;">
                    <div style="font-size:30px;font-weight:800;color:#6c5ce7;">{len(grouped_mnc)}</div>
                    <div style="font-size:12px;color:#888;margin-top:4px;">MNCs Hiring</div>
                </div>
            </td>
        </tr>
    </table>
    <!-- Short Script Hook -->
    <div style="background:linear-gradient(135deg,#00b894,#00cec9);border-radius:12px;padding:20px 24px;margin-bottom:28px;color:white;">
        <div style="font-size:11px;opacity:0.85;margin-bottom:6px;letter-spacing:2px;"> THIS WEEK'S SHORT SCRIPT HOOK</div>
        <div style="font-size:15px;font-weight:700;line-height:1.6;">
            "This week I found {total} QA Automation jobs — {len(mnc_jobs)} of them from top MNCs in India.
            Here are the ones you should apply to RIGHT NOW before they close..."
        </div>
    </div>
    <!-- Generated time -->
    <div style="background:#fff8e7;border:1px solid #ffd970;border-radius:8px;padding:12px 16px;margin-bottom:24px;font-size:12px;color:#7d6000;">
 Generated: {datetime.now().strftime("%d %b %Y, %I:%M %p")} &nbsp;|&nbsp; Powered by JSearch API + QACraft Automation
    </div>
    <!-- MNC Jobs -->
    <h2 style="font-size:17px;color:#1a1a2e;margin-bottom:16px;font-weight:700;"> MNC Job Openings</h2>
    {mnc_blocks if mnc_blocks else '<p style="color:#888;padding:20px;background:white;border-radius:8px;text-align:center;">No MNC jobs found this week.</p>'}
    <!-- Other Jobs -->
    {other_block}
    <!-- Footer -->
    <div style="text-align:center;padding:20px 0;border-top:1px solid #eee;margin-top:16px;">
        <p style="color:#aaa;font-size:11px;margin:0;">Generated by QACraft Job Radar  | This report is for personal content creation use.</p>
    </div>
</div>
</body></html>"""
    return html
# ─────────────────────────────────────────────
# SEND EMAIL
# ─────────────────────────────────────────────
def send_email(html_content, total_jobs):
    try:
        week_str = datetime.now().strftime("Week of %d %B %Y")
        subject = f" QACraft Job Radar | {total_jobs} QA Jobs Found | {week_str}"
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = CONFIG["sender_email"]
        msg["To"] = CONFIG["recipient_email"]
        msg.attach(MIMEText(html_content, "html"))
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(CONFIG["sender_email"], CONFIG["sender_password"])
            server.sendmail(CONFIG["sender_email"], CONFIG["recipient_email"], msg.as_string())
        print(f" Email sent to {CONFIG['recipient_email']}")
        return True
    except Exception as e:
        import traceback
        print(f" Email failed: {e}")
        traceback.print_exc()
        return False
# ─────────────────────────────────────────────
# MAIN RUNNER
# ─────────────────────────────────────────────
def run_job_report():
    print("\n" + "="*50)
    print(" QACraft Job Radar Starting...")
    print(f" {datetime.now().strftime('%d %b %Y, %I:%M %p')}")
    print("="*50)
    all_jobs = []
    for keyword in CONFIG["job_keywords"]:
        print(f"\n Searching: {keyword}")
        jobs = fetch_jobs_jsearch(keyword, max_results=50)
        all_jobs.extend(jobs)
        print(f"✓ Found: {len(jobs)} jobs")
    all_jobs = deduplicate_jobs(all_jobs)
    mnc_count = len([j for j in all_jobs if j.get("is_mnc")])
    print(f"\n Total unique jobs: {len(all_jobs)}")
    print(f" MNC jobs: {mnc_count}")
    if not all_jobs:
        print(" No jobs found. Check API key or internet connection.")
        return
    print("\n Building email report...")
    week_str = datetime.now().strftime("Week of %d %B %Y")
    html = build_email_html(all_jobs, week_str)
    print(" Sending email...")
    send_email(html, len(all_jobs))
    print("\n All done!")
    print("="*50)
# ─────────────────────────────────────────────
# ENTRY POINT
# ─────────────────────────────────────────────
if __name__ == "__main__":
    run_job_report()