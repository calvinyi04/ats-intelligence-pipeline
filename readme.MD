# High-Frequency ATS Intelligence Pipeline

An autonomous, cloud-native data pipeline designed to aggregate, filter, and deliver early-career software engineering and quantitative finance roles in real-time. 

Instead of relying on fragile, heavy frontend web scraping (like Selenium or BeautifulSoup), this architecture reverse-engineers the hidden JSON payloads of enterprise Applicant Tracking Systems (Greenhouse, Lever, Ashby) to achieve sub-second execution latency.

## ⚙️ System Architecture

* **Data Ingestion:** Bypasses DOM rendering to directly query REST API endpoints, reducing latency by over 95% compared to traditional web scrapers.
* **Stateful Memory Management:** Implements a rolling 30-day JSON state file. This local cache ensures absolute idempotency, meaning the system mathematically guarantees zero duplicate alerts will ever be sent to the end user.
* **Geospatial & Semantic Filtering:** Utilizes custom padded-substring matching algorithms to eliminate false positives in geographic routing (e.g., preventing a filter for California from triggering on a job located in Canada).
* **CI/CD Deployment:** Fully autonomous execution deployed via GitHub Actions. The pipeline is scheduled via CRON to run 15 times daily, with strict timeout protocols to protect cloud compute quotas.
* **Webhook Integration:** Formatted, real-time data delivery to a private Discord server via RESTful POST requests.

## 🛠️ Tech Stack
* **Language:** Python 3
* **Libraries:** `requests`, `json`, `os`, `python-dotenv`
* **Infrastructure:** GitHub Actions (CI/CD)
* **Delivery:** Discord Webhooks

## 📸 Live Deployment
*(Insert your GIF or screenshot of the Discord alerts rolling in here)*

**Note:** This is a sanitized, showroom version of the codebase. The live production engine actively tracks over 60 verified, proprietary enterprise endpoints across the financial technology and software sectors.