import pandas as pd
import pymysql
import csv
import os
import time

# Ensure docs directory exists
os.makedirs("docs", exist_ok=True)

# Database connection details
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",  # change if needed
    "database": "sodo_lms"
}

# Path to Q&A dataset
OUTPUT_FILE = "docs/generated_land_qa_dataset.csv"

def fetch_land_records():
    conn = pymysql.connect(**DB_CONFIG)
    query = "SELECT * FROM lands"
    df = pd.read_sql(query, conn)
    conn.close()
    return df

def generate_qa(land_df):
    qa_pairs = []
    for _, row in land_df.iterrows():
        parcel_id = str(row["LandID"])
        owner = row["OwnerName"]
        location = row["location"]
        area = row["Area"]
        land_use = row["LandUseType"]
        value = row["amount"]

        qa_pairs.extend([
            {"Question": f"Who owns parcel {parcel_id}?", "Answer": f"The owner of parcel {parcel_id} is {owner}."},
            {"Question": f"What is the size of {parcel_id}?", "Answer": f"The area of parcel {parcel_id} is {area} square meters."},
            {"Question": f"Where is {parcel_id} located?", "Answer": f"Parcel {parcel_id} is located in {location}."},
            {"Question": f"What is the land use type of {parcel_id}?", "Answer": f"Parcel {parcel_id} is used for {land_use} purposes."},
            {"Question": f"How much is {parcel_id} valued at?", "Answer": f"The land {parcel_id} is valued at {value} ETB."}
        ])
    return qa_pairs

def save_to_csv(qa_pairs):
    pd.DataFrame(qa_pairs).to_csv(OUTPUT_FILE, index=False, quoting=csv.QUOTE_ALL)
    print(f"✅ Q&A dataset updated ({len(qa_pairs)} rows)")

# Track last record count
last_count = 0

print("🔄 Auto-updating Q&A service started...")

while True:
    land_df = fetch_land_records()
    current_count = len(land_df)

    if current_count != last_count:
        print(f"🆕 Change detected! {current_count - last_count:+} records difference.")
        qa_pairs = generate_qa(land_df)
        save_to_csv(qa_pairs)
        last_count = current_count
    else:
        print("✅ No new records. Waiting...")

    time.sleep(60)  # check every 60 seconds
