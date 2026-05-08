# High-Frequency ATS Intelligence Pipeline

An autonomous, cloud-native data pipeline designed to aggregate, filter, and deliver early-career software engineering and quantitative finance roles in real-time. 

Instead of relying on fragile, heavy frontend web scraping (like Selenium or BeautifulSoup), this architecture reverse-engineers the hidden JSON payloads of enterprise Applicant Tracking Systems (Greenhouse, Lever, Ashby) to achieve sub-second execution latency.

## ⚙️ System Architecture & Compute Efficiency

Traditional web scrapers that load full DOMs are notoriously slow and computationally expensive. This project was explicitly designed to bypass the frontend and query REST APIs directly, enabling high-frequency execution without exhausting CI/CD quotas.

* **High-Frequency CRON Execution:** The pipeline autonomously runs **15 times per day** via GitHub Actions. Because the API routing is heavily optimized, it evaluates 60+ enterprise endpoints globally in under 90 seconds per run, utilizing a fraction of free-tier cloud compute.
* **Stateful Memory Management:** Implements a rolling 30-day JSON state file. This local cache ensures absolute idempotency, meaning the system mathematically guarantees zero duplicate alerts will ever be sent to the end user, even at 15 executions a day.
* **Geospatial & Semantic Filtering:** Utilizes custom padded-substring matching algorithms to eliminate false positives in geographic routing (e.g., preventing a filter for California from triggering on a job located in Canada).
* **Discord Integration:** Formatted, real-time intelligence delivery to a private Discord server via RESTful POST requests.

## 🛠️ Tech Stack

* **Language:** Python 3
* **Libraries:** `requests`, `json`, `os`, `python-dotenv`
* **Infrastructure:** GitHub Actions (CI/CD)
* **Delivery:** Discord Webhooks

## 📸 Live Deployment
<img src="demo.png" width="600" alt="Pipeline Demo">

**Note:** This is a sanitized, showroom version of the codebase. The live production engine actively tracks over 60 verified, proprietary enterprise endpoints across the financial technology and software sectors.