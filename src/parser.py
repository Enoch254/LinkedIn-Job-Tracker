import re
from bs4 import BeautifulSoup

def clean_text(text):
    """Cleans up whitespace and newlines."""
    if not text:
        return ""
    return " ".join(text.split())

def parse_email(email_data):
    """Extracts job details from email data."""
    subject = email_data.get('subject', '')
    body = email_data.get('body', '')
    date = email_data.get('date')
    
    job_title = "Unknown"
    company = "Unknown"
    job_url = ""
    status = "Applied" # Default status
    
    # 1. Parsing Subject for patterns
    
    # --- STATUS: VIEWED ---
    if "application was viewed" in subject.lower():
        status = "Viewed"
        # Pattern: "Your application for [Role] was viewed by [Company]"
        match = re.search(r"Your application for (.+) was viewed by (.+)", subject, re.IGNORECASE)
        if match:
            job_title = match.group(1).strip()
            company = match.group(2).strip()

    # --- STATUS: REJECTED ---
    elif any(x in subject.lower() for x in ["not selected", "unsuccessful", "update on your application"]):
        # Often these are generic updates, but treating "not selected" as rejection
        # Pattern: "Update on your application to [Company]" -> likely rejection or interview
        if "not selected" in subject.lower() or "unsuccessful" in subject.lower():
            status = "Rejected"
        else:
             status = "Update" # Could be interview or rejection
             
        match = re.search(r"application to (.+)", subject, re.IGNORECASE)
        if match:
            company = match.group(1).strip()

    # --- STATUS: APPLIED (Confirmation) ---
    else:
        # Pattern: "You applied for [Job Title] at [Company]"
        match = re.search(r"You applied for (.+) at (.+)", subject, re.IGNORECASE)
        if match:
            job_title = match.group(1).strip()
            company = match.group(2).strip()

        # Pattern: "Application sent: [Job Title] at [Company]"
        match = re.search(r"Application sent: (.+) at (.+)", subject, re.IGNORECASE)
        if match:
            job_title = match.group(1).strip()
            company = match.group(2).strip()

        # Pattern: "Easy Apply: [Job Title] at [Company]"
        match = re.search(r"Easy Apply: (.+) at (.+)", subject, re.IGNORECASE)
        if match:
            job_title = match.group(1).strip()
            company = match.group(2).strip()
            
        # Pattern: "Your application to [Company]" (Company only)
        if company == "Unknown":
            match = re.search(r"Your application to (.+)", subject, re.IGNORECASE)
            if match:
                company = match.group(1).strip()

    # 2. Parsing Body for specific details if missing
    soup = BeautifulSoup(body, 'html.parser')
    text_body = soup.get_text(separator=' ', strip=True) 
    
    if job_title == "Unknown":
        # Look for "Job: [Title]"
        match = re.search(r"Job:\s*(.+)", text_body, re.IGNORECASE)
        if match:
             job_title = match.group(1).strip()
             
    # Validation: Ensure Job Title is not a URL
    if job_title.startswith("http") or "www." in job_title:
        job_title = "Unknown"

    # 3. Extract Job URL
    urls = re.findall(r'(https?://[^\s]+)', body)
    for url in urls:
        if "linkedin.com/jobs/view" in url:
            job_url = url
            break
        if "bit.ly" in url or "lnkd.in" in url: 
             if not job_url: job_url = url
    
    return {
        "Job Title": clean_text(job_title) if job_title != "Unknown" else clean_text(subject),
        "Company": clean_text(company),
        "Date Applied": date.strftime("%Y-%m-%d") if date else "Unknown",
        "Job URL": job_url,
        "Status": status,
        "Notes": "Auto-Parsed" if job_title != "Unknown" else "Manual Review Needed"
    }
