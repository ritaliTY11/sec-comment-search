import requests
from pathlib import Path

def download():
    """download 10K & 10Q form correspondence from 2020 to 2024"""
    search_idx = "https://efts.sec.gov/LATEST/search-index?q=%22Discussion%20and%20Analysis%20of%20Financial%20Condition%22%20%22Form%2010-K%22&dateRange=custom&category=custom&startdt=2020-01-01&enddt=2024-12-31&forms=UPLOAD"
    user = Path(".env").read_text(encoding="utf-8").split()[3]
    h = {"User-Agent": user, "Accept-Language": "en"}
    r = requests.get(search_idx, headers=h, timeout=10)
    log = []
    Path("data/letters").mkdir(parents=True, exist_ok=True)
    csv_path = Path("data/letters/log.csv")
    # Initialize log.csv
    if not csv_path.exists():
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            csv_path.DictWriter(f, fieldnames=[
                "adsh", "company", "date", "file_name"]).writeheader()
    # Initialize seen letters set from log.csv
    with open(csv_path, "r", newline="", encoding="utf-8") as f:
        seen = {row["adsh"] for row in csv_path.DictReader(f)}
    # Fetch letters
    for info in r.json()["hits"]["hits"]:
        if info["file_type"] != "TEXT-EXTRACT":
            pass
        if info["adsh"] in seen:
            pass
        id = "".join(info["adsh"].split("-"))
        fname = info["_id"].split(":")[1]
        company = info["_source"]["ciks"][0]
        date = info["file_date"]
        url = f"https://www.sec.gov/Archives/edgar/data/{company}/{id}/{fname}"
        try:
            r = requests.get(url, headers=h, timeout=10)
            r.raise_for_status()
        except requests.RequestException as e:
            print("failed:", id, e)
            continue 
        cname = f"{info["adsh"]}.txt")
        p = Path(f"dat/letters/{cname}")
        try:
            p.write_text(r.text, encoding="utf-8")
        except OSError as e:
            print("could not save", p, e)
            raise
        log.append({"adsh": info["adsh"],
                    "company": company,
                    "date": date, 
                    "file_name": cname})
    # Update log
    with open(csv_path, "a", newline="", encoding="utf-8") as f:
        writer = csv_path.DictWriter(f, fieldnames=[
            "adsh", "company", "date", "file_name"])
        writer.writerows(log)
    

if __name__ == "__main__":
    download()
