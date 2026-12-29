import re
from pathlib import Path
from datetime import datetime

ending = {"We remind you", "In closing", "Please contact", "You may contact"}

def is_page_num(s: str) -> bool:
    s = s.strip()
    match = re.fullmatch(r"Page \d+", s)
    if not match:
        return False
    return True

def is_date(s: str) -> bool:
    s = s.strip()
    try:
        dt = datetime.strptime(s, "%B %d, %Y")
        return True
    except ValueError:
        return False

def is_end(s: str) -> bool:
    s = s.strip()
    for e in ending:
        if s.startswith(e):
            return True
    return False

def build_skip_headers(text: list) -> tuple[list, int]:
    """
    build a short list of headers and find index of a letter's starting line
    """
    i = 0
    headers = []
    while not is_date(text[i]):
        i += 1
    headers.append(text[i]) # add date
    i += 2 # skip the blank line under the first occurance of date
    print(text[i])
    while text[i]:
        headers.append(text[i].strip())
        i += 1
    for t in text[i:]:
        if not t or len(text[i]) < 4:
            i += 1
            continue
        elif text[i][:5] == "Dear ":
            break
        else:
            i += 1
    return headers, i

def clean(text: list) -> list:
    """return text list with front matters, letter headers and ending removed"""
    cleaned = []
    headers, start = build_skip_headers(text)
    if len(headers) < 6:
        print("incorrect header parsing")
        raise ValueError
    name = headers[1].strip()
    date = headers[0].strip()
    in_headers = False
    for t in text[start:]:
        if in_headers:
            continue
        elif t.strip() == name:
            in_headers = True
        elif t.strip() == date:
            if in_headers:
                in_headers = False
        elif is_end(t):
            break
        else:
            cleaned.append(t)
    return cleaned

def splitter():
    text = ... #splitlines, list
    text = clean(text)
    return None

if __name__ == "__main__":
    text = Path("data/letters/0000000000-24-011697.txt").read_text(encoding="utf-8").splitlines()
    print(clean(text))