from pathlib import Path
import logging
from config import DATABASE_URL, CREDENTIALS_JSON
import csv
import requests
from bs4 import BeautifulSoup
from concurrent.futures import ThreadPoolExecutor
import firebase_admin
from firebase_admin import credentials, db
import json

script_dir = Path(__file__).parent

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%H:%M:%S",
    handlers=[
        logging.FileHandler(script_dir / "scraper.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

def scrape_indiabix(category, topic, topic_number, start_page, end_page):
    topic_folder = script_dir / category / topic
    topic_folder.mkdir(parents=True)
    file_index = 1
    headers = {
        "User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/157.0.8103.81 Safari/537.36"
    }

    with requests.Session() as session:
        session.headers.update(headers)
        for i in range(start_page, end_page + 1):
            try:
                page_number = topic_number * 10 + i
                url = f"https://www.indiabix.com/{category}/{topic}/{page_number:06d}"
                
                response = session.get(url, timeout=15)
                response.raise_for_status()

                soup = BeautifulSoup(response.text, "html.parser")
                elems = soup.find_all("div", class_="bix-div-container")
                logging.info(f"{len(elems)} items found on page {i}")

                for elem in elems:
                    file_path = topic_folder / f"{file_index}.html"
                    file_path.write_text(str(elem), encoding="utf-8")
                    file_index += 1

            except requests.RequestException as e:
                logging.error(f"Error on page {i}: {e}")
                raise

def process_html_files(file_path):
    try:
        soup = BeautifulSoup(file_path.read_text(encoding="utf-8"), 'html.parser')

        question = soup.find("div", class_="bix-td-qtxt")
        question_text = question.get_text(strip=True) 

        options = soup.find("div", class_="bix-tbl-options")
        options_list = [opt.get_text(strip=True) for opt in options.find_all("div", class_="bix-td-option-val")] 

        if len(options_list) != 4:
            return None

        answer_input = soup.find("input", class_="jq-hdnakq")
        answer = answer_input['value'] 

        explanation = soup.find("div", class_="bix-ans-description")
        explanation_text = explanation.get_text(strip=True) if explanation else "N/A"

        return {"question": question_text, "options": options_list, "answer": answer, "explanation": explanation_text}
    except Exception as e:
        logging.error(f"Error processing file {file_path}: {e}")
        return None

def realtime_firebase(category, topic):
    db_path = f"Questions/{category}/{topic}"
    ref = db.reference(db_path)
    
    topic_folder = script_dir / category / topic
    files = sorted(topic_folder.glob("*.html"), key=lambda x: int(x.stem))
    
    BATCH_SIZE = 20
    batch = {}
    uploaded_count = 0

    with ThreadPoolExecutor() as executor:
        for result in executor.map(process_html_files, files):
            if not result:
                continue

            qid = ref.push().key
            batch[qid] = result
            
            if len(batch) == BATCH_SIZE:
                try:
                    ref.update(batch)
                    uploaded_count += len(batch)
                    logging.info(f"Uploaded batch of {len(batch)} questions")
                    batch.clear()
                except Exception as e:
                    logging.error(f"Batch upload failed: {e}")
                    raise

    if batch:
        try:
            ref.update(batch)
            uploaded_count += len(batch)
            logging.info(f"Uploaded final batch of {len(batch)} questions")
        except Exception as e:
            logging.error(f"Final batch upload failed: {e}")
            raise

    logging.info(f"Finished uploading {uploaded_count} questions for {category}/{topic}")

if __name__ == "__main__":
    cred = credentials.Certificate(json.loads(CREDENTIALS_JSON))
    firebase_admin.initialize_app(cred, {"databaseURL": DATABASE_URL})
    logging.info("Firebase initialized successfully!")

    categories = ["aptitude", "Verbal-Reasoning", "Logical-Reasoning"]
    for category in categories:
        csv_file_path = script_dir/"data"/f"{category}.csv"
        with open(csv_file_path, newline='', encoding='utf-8') as csvfile:
            reader = csv.reader(csvfile)
            next(reader, None) 

            for row in reader:
                topic, topic_number, start_page, end_page = row
                scrape_indiabix(category, topic, int(topic_number), int(start_page), int(end_page))
                realtime_firebase(category, topic)
                logging.info(f"Completed processing for category: {category}, topic: {topic}")
