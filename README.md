# Indiabix Web Scraper

This Python script scrapes questions from [Indiabix](https://www.indiabix.com/), processes the extracted HTML files into structured data, and uploads them to Firebase Realtime Database.

## What it does

1. Scrapes questions from Indiabix based on category and topic.
2. Processes and extracts relevant question data (question, options, answer, explanation).
3. Saves extracted data as CSV files.
4. Uploads structured data to Firebase Realtime Database.
5. The script automatically retries when an internet issue is detected.

```text
.
├── data/                  # CSV files containing URL parameters for each topic
├── base.apk               # Scraped data used in Android application APK
├── Logical-Reasoning/     # Scraped Logical Reasoning data
├── Verbal-Reasoning/      # Scraped Verbal Reasoning data
└── aptitude/              # Scraped Aptitude data
```
## Result:
<img width="1423" height="654" alt="IMG" src="https://github.com/user-attachments/assets/0cc5115d-7829-40a2-8f28-42847a85a1d0" />
