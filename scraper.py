"""
This is a sanitized version of the production scraper. 
The live production engine tracks 60+ enterprise ATS endpoints (Greenhouse, Lever, Ashby) 
using GitHub Actions for real-time Discord webhook alerts.

Architecture Highlights:
- Sub-second API targeting (bypassing heavy frontend scraping)
- Rolling 30-day stateful memory (JSON-based) to ensure strictly net-new alerts
- Multi-threaded CI/CD execution via GitHub Actions
- Scrapes 
"""

import requests
import json
import time
import os
from dotenv import load_dotenv

STATE_FILE = "seen_jobs.json"
RETENTION_PERIOD = 30 * 24 * 60 * 60 

def load_seen_jobs():
    if not os.path.exists(STATE_FILE): return {}
    try:
        with open(STATE_FILE, "r") as f:
            data = json.load(f)
        now = time.time()
        return {url: ts for url, ts in data.items() if (now - ts) < RETENTION_PERIOD}
    except: return {}

def save_seen_jobs(seen_dict):
    with open(STATE_FILE, "w") as f: json.dump(seen_dict, f)

def send_discord_alert(new_jobs, webhook_url):
    if not webhook_url: return
    content = "🚨 **NEW 2027 SWE/QUANT ROLES FOUND** 🚨\n\n"
    for job in new_jobs:
        job_info = f"**[{job['Company']}]** {job['Title']}\n📍 {job['Location']}\n🔗 {job['URL']}\n\n"
        if len(content) + len(job_info) > 1900:
            requests.post(webhook_url, json={"content": content})
            content = job_info
        else: content += job_info
    if content: requests.post(webhook_url, json={"content": content})

def check_greenhouse(company, base_roles, grad_identifiers, us_locations, exclude_terms):
    url = f"https://boards-api.greenhouse.io/v1/boards/{company}/jobs"
    return process_api_request(url, company, 'Greenhouse', base_roles, grad_identifiers, us_locations, exclude_terms, 'jobs', 'title', ['location', 'name'], 'absolute_url')

def check_lever(company, base_roles, grad_identifiers, us_locations, exclude_terms):
    url = f"https://api.lever.co/v0/postings/{company}?mode=json"
    return process_api_request(url, company, 'Lever', base_roles, grad_identifiers, us_locations, exclude_terms, None, 'text', ['categories', 'location'], 'hostedUrl')

def check_ashby(company, base_roles, grad_identifiers, us_locations, exclude_terms):
    url = f"https://api.ashbyhq.com/posting-api/job-board/{company}"
    return process_api_request(url, company, 'Ashby', base_roles, grad_identifiers, us_locations, exclude_terms, 'jobs', 'title', ['location'], 'jobUrl')

def process_api_request(url, company_name, ats_name, base_roles, grad_identifiers, us_locations, exclude_terms, jobs_key, title_key, loc_path, url_key):
    matches = []
    try:
        response = requests.get(url, timeout=10)
        if response.status_code != 200: return matches

        data = response.json()
        jobs = data.get(jobs_key, []) if jobs_key else data
        
        for job in jobs:
            title = job.get(title_key, '').lower()
            location = job
            for key in loc_path:
                location = location.get(key, '') if isinstance(location, dict) else str(location)
            location = location.lower() if isinstance(location, str) else ''

            search_string = f"{title} {location}"
            
            if any(exclude in search_string for exclude in exclude_terms): continue
            if not any(loc in location for loc in us_locations): continue
                
            is_target_role = any(role in title for role in base_roles)
            is_new_grad = any(identifier in title for identifier in grad_identifiers)
            is_explicit_entry_level = ("engineer i " in search_string) or (" i," in search_string)
            
            if is_target_role and (is_new_grad or is_explicit_entry_level):
                matches.append({
                    'Company': company_name.capitalize(),
                    'Title': job.get(title_key),
                    'Location': location.title(),
                    'URL': job.get(url_key)
                })
    except: pass
    return matches

if __name__ == "__main__":
    load_dotenv()

    base_roles = ['software', 'swe', 'quant', 'developer', 'engineer']
    grad_identifiers = ['new grad', 'early career', '2027', 'graduate', 'campus', 'entry level', 'university', 'college']
    
    valid_us_locations = [
        'new york', 'nyc', 'chicago', 'boston', 'new jersey', ' united states', ', usa', ' usa', 'usa', 'us ', ', us', 'remote us', 'remote - us', 'remote (us)',
        'austin', 'texas', 'california', 'san francisco', 'seattle', 'illinois', 'colorado', 'pennsylvania', 'georgia', 'north carolina',
        ', tx', ', ca', ', wa', ', il', ', co', ', pa', ', ga', ', nc', ', ny', ', ma', ', nj'
    ]
    
    exclude_keywords = [
        'senior', 'sr.', 'sr ', 'staff', 'principal', 'lead', 'manager', 'director', 'head', 'vp', 
        ' ii', 'ii,', '(ii)', ' iii', 'phd', 'intern', 'internship', 'contractor', 'apprentice'
    ]
    #any companies that you are targeting
    target_boards = {
        'greenhouse': ['discord', 'roblox'],
        'lever': ['palantir'],
        'ashby': ['notion']
    }
    
    seen_jobs = load_seen_jobs()
    all_current_postings = []
    
    for ats, companies in target_boards.items():
        for company in companies:
            if ats == 'greenhouse':
                jobs = check_greenhouse(company, base_roles, grad_identifiers, valid_us_locations, exclude_keywords)
            elif ats == 'lever':
                jobs = check_lever(company, base_roles, grad_identifiers, valid_us_locations, exclude_keywords)
            elif ats == 'ashby':
                jobs = check_ashby(company, base_roles, grad_identifiers, valid_us_locations, exclude_keywords)
                
            if jobs:
                all_current_postings.extend(jobs)

    net_new_jobs = []
    current_timestamp = time.time()
    
    for job in all_current_postings:
        if job['URL'] not in seen_jobs:
            net_new_jobs.append(job)
            seen_jobs[job['URL']] = current_timestamp

    if net_new_jobs:
        webhook = os.environ.get('DISCORD_WEBHOOK')
        send_discord_alert(net_new_jobs, webhook)
        save_seen_jobs(seen_jobs)
    else:
        save_seen_jobs(seen_jobs)