# IndiaBIX Web Scraper

Contributed to the development of an Android application [QuizApp](https://github.com/Hemant-Kshirsagar22/QuizApp), a group project that required a question bank for quizzes.

My task was to build a question database by scraping data from [IndiaBIX](https://www.indiabix.com/).

This Python web scraper extracts questions, options, answers, and explanations across multiple topics and categories, processes the extracted data, and uploads it to **Firebase Realtime Database**.

1. Scrapes questions from IndiaBIX based on categories and topics using the `requests` library.
2. Processes HTML files and extracts questions, options, answers, and explanations using the Beautiful Soup library.
3. Uploads processed data directly to Firebase Realtime Database without storing it in intermediate CSV files.
4. Uses batch uploads and multithreading for faster processing.

```text
├── data/                  # CSV files containing URL parameters for each topic
├── base.apk               # Android application APK
├── Logical-Reasoning/     # Scraped Logical Reasoning HTML files
├── Verbal-Reasoning/      # Scraped Verbal Reasoning HTML files
└── aptitude/              # Scraped Aptitude HTML files
```

| Category          | Topics Processed | Questions Uploaded |
| ----------------- | ---------------: | -----------------: |
| Aptitude          |               35 |                584 |
| Verbal-Reasoning  |               11 |                383 |
| Logical-Reasoning |               10 |                133 |
| **Total**         |           **56** |          **1,100** |

## Result:

<img width="1416" height="607" alt="Screenshot 2026-12-04 012408" src="https://github.com/user-attachments/assets/25655644-3b83-4cbd-ba64-aa9025db39a9" />
