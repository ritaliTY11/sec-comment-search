import requests
from pathlib import Path
import csv
import time

def download(year, page, start):
    """
    download 10K & 10Q form correspondence given year (year), 
    search page number (page), and number of documents to skip (start)
    """
    Path("data/letters").mkdir(parents=True, exist_ok=True)
    csv_path = Path("data/log.csv")
    # Initialize log.csv
    if not csv_path.exists():
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            csv.DictWriter(f, fieldnames=[
                "adsh", "company", "cik", "date", "url", "file_name"]).writeheader()
    # Initialize seen letters set from log.csv
    with open(csv_path, "r", newline="", encoding="utf-8") as f:
        seen = {row["adsh"] for row in csv.DictReader(f)}
    # Fetch search index page
    search_idx = f"https://efts.sec.gov/LATEST/search-index?q=%22Discussion%20and%20Analysis%20of%20Financial%20Condition%22%20%22Form%2010-K%22&dateRange=custom&category=custom&startdt={year}-01-01&enddt={year}-12-31&forms=UPLOAD&page={page}&from={start}"
    user = Path(".env").read_text(encoding="utf-8").split('"')[1]
    h = {"User-Agent": user, "Accept-Language": "en"}
    r = requests.get(search_idx, headers=h, timeout=10)
    r.raise_for_status()
    # Fetch letters
    for info in r.json()["hits"]["hits"]:
        source = info["_source"]
        if source["file_type"] != "TEXT-EXTRACT":
            continue
        if source["adsh"] in seen:
            continue
        time.sleep(1)
        id = "".join(source["adsh"].split("-"))
        fname = info["_id"].split(":")[1]
        cik = source["ciks"][0]
        date = source["file_date"]
        company = source["display_names"][0]
        url = f"https://www.sec.gov/Archives/edgar/data/{cik}/{id}/{fname}"
        try:
            r = requests.get(url, headers=h, timeout=10)
            r.raise_for_status()
        except requests.HTTPError as e:
            print(id,":", e)
            if e.response.status_code in (403, 429):
                raise
            continue
        except requests.RequestException as e:
            print("failed:", id, e)
            continue
        cname = f"{source["adsh"]}.txt"
        p = Path(f"data/letters/{cname}")
        try:
            p.write_text(r.text, encoding="utf-8")
        except OSError as e:
            print("could not save", p, e)
            raise
        # Update log
        with open(csv_path, "a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=[
                "adsh", "company", "cik", "date", "url", "file_name"])
            writer.writerow({"adsh": source["adsh"],
                    "cik": cik,
                    "company": company,
                    "date": date, 
                    "url": url,
                    "file_name": cname})


if __name__ == "__main__":
    years = range(2020,2026)
    pages = [1, 2]
    start = 0
    for y in years:
        for p in pages:
            download(y, p, start)
