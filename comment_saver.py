from splitter import splitter
from pathlib import Path
import csv

def comment_saver():
    """save comments from logged letters in comment_log.csv"""
    csv_path = Path("data/comment_log.csv")
    FIELD_NAMES = ["cid", "comment", "is_mdna", "adsh", 
                    "company", "cik", "date", "url", "file_name"]
    # Rebuild comment_log.csv
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELD_NAMES).writeheader()
    for path in sorted(Path("data/letters").glob("*.txt")):
        adsh = path.name[:-4]
        text = path.read_text(encoding="utf-8").splitlines()
        # fetch letter info from log.csv
        with open(Path("data/log.csv"), "r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            source_row = next((row for row in reader if row["adsh"] == adsh), None)
        if not source_row:
            print(f"{adsh}: unlogged adsh")
            continue
        # build comment_log.csv
        for c in splitter(text):
            is_mdna = "Y" if c["is_mdna"] else "N"
            cid = f"{source_row["adsh"]}_{c["number"]}"
            comment = c["text"]
            new_row = {"cid": cid, "comment": comment, "is_mdna": is_mdna} | source_row
            with open(csv_path, "a", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, FIELD_NAMES)
                writer.writerow(new_row)
            
if __name__ == "__main__":
    comment_saver()

