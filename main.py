import logging
from config import DATABASE_URL, CREDENTIALS_JSON
import socket
from pathlib import Path
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
import pandas as pd
import csv
import firebase_admin
from firebase_admin import credentials, db
import ast
import json

script_dir = Path(__file__).resolve().parent

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%H:%M:%S",
    handlers=[
        logging.FileHandler(script_dir / "scraper.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

def is_internet_available():
    try:
        socket.create_connection(("8.8.8.8", 53), timeout=2)
        return True
    except OSError:
        return False

def scrape_indiabix(category, topic, topic_number, start_page, end_page):
    topic_folder = script_dir / category / topic
    topic_folder.mkdir(parents=True)

    options = webdriver.ChromeOptions()
    options.add_argument("--headless")

    prefs = {
        "profile.managed_default_content_settings.images": 2,
        "profile.managed_default_content_settings.stylesheets": 2,
        "profile.managed_default_content_settings.fonts": 2
    }
    options.add_experimental_option("prefs",prefs)
    driver = webdriver.Chrome(options=options)
    wait = WebDriverWait(driver, 10)
    file_index = 0

    for i in range(start_page, end_page + 1):
        while True:
            while not is_internet_available():
                logging.warning("Internet disconnected. Retrying in 10 seconds...")
                time.sleep(10)
            try:
                page_number = int(topic_number) * 10 + i
                url = f"https://www.indiabix.com/{category}/{topic}/{page_number:06d}"
                driver.get(url)
                wait.until(EC.presence_of_element_located((By.CLASS_NAME, "bix-div-container")))
                elems = driver.find_elements(By.CLASS_NAME, "bix-div-container")
                logging.info(f"{len(elems)} items found on page {i}")

                for elem in elems:
                    content = elem.get_attribute("outerHTML")
                    file_path = topic_folder / f"{file_index}.html"
                    file_path.write_text(content, encoding="utf-8")
                    file_index += 1
                break
            except Exception as e:
                logging.error(f"Error on page {i}: {e}. Retrying the same page...")
                time.sleep(10)
    driver.quit()
    
def process_html_files(category, topic):
    topic_folder = script_dir / category / topic
    output_csv = topic_folder / f"{topic}.csv"
    data = []
    
    files = sorted(topic_folder.glob("*.html"), key=lambda x: int(x.stem))
    for file in files:
        try:
            soup = BeautifulSoup(file.read_text(encoding="utf-8"), 'html.parser')

            question = soup.find("div", class_="bix-td-qtxt")
            question_text = question.get_text(strip=True) 

            options_div = soup.find("div", class_="bix-tbl-options")
            options = [opt.get_text(strip=True) for opt in options_div.find_all("div", class_="bix-td-option-val")]
            if len(options) != 4:
                continue
            
            answer_input = soup.find("input", class_="jq-hdnakq")
            answer = answer_input['value'] 

            explanation_div = soup.find("div", class_="bix-ans-description")
            explanation = explanation_div.get_text(strip=True) if explanation_div else "N/A"

            data.append({
                "question": question_text,
                "options": options,
                "answer": answer,
                "explanation": explanation
            })
            logging.info(f"Processed file: {file.name}")
        except Exception as e:
            logging.error(f"Error processing file {file.name}: {e}")
                   
    df = pd.DataFrame(data)
    df.to_csv(output_csv, index=False)
    logging.info(f"Data saved to {output_csv}")
    return output_csv

def realtime_firebase(category, csv_path, topic):
    db_path = f"Questions/{category}/{topic}"
    ref = db.reference(db_path)

    with csv_path.open(newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)

        for idx, row in enumerate(reader):
            while not is_internet_available():
                logging.warning("Internet disconnected. Waiting to reconnect...")
                time.sleep(30)
            try:
                options_list = ast.literal_eval(row["options"])
                question_data = {
                    "question": row["question"],
                    "options": options_list,
                    "answer": row["answer"],
                    "explanation": row["explanation"]
                }

                ref.push(question_data)
                logging.info(f"Uploaded: {question_data}".replace("→", "->"))

            except Exception as e:
                logging.error(f"Error uploading row {idx}: {row} - {e}")
                raise

if __name__ == "__main__":
    cred = credentials.Certificate(json.loads(CREDENTIALS_JSON))
    firebase_admin.initialize_app(cred, {"databaseURL": DATABASE_URL})
    logging.info("Firebase initialized successfully!")

    categories = ["aptitude", "Verbal-Reasoning", "Logical-Reasoning"]
    for category in categories:
        csv_file_path = script_dir / "data" / f"{category}.csv"

        with csv_file_path.open(newline='', encoding='utf-8') as csvfile:
            reader = csv.reader(csvfile)
            next(reader, None)

            for row in reader:
                topic, topic_number, start_page, end_page = row
                scrape_indiabix(category, topic, topic_number, int(start_page), int(end_page))
                csv_file = process_html_files(category, topic)
                realtime_firebase(category, csv_file, topic)
                logging.info(f"Completed processing for category: {category}, topic: {topic}")
