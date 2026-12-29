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
    headers.append(text[i].strip()) # add date
    i += 2 # skip the blank line under the first occurance of date
    while text[i]:
        headers.append(text[i].strip())
        i += 1
    for t in text[i:]:
        if not t or len(text[i]) < 4:
            i += 1
            continue
        elif text[i].strip()[:5] == "Dear ":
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
    header_start = [headers[1], headers[0]]
    is_headers = False
    was_headers = False
    for t in text[start:]:
        if is_page_num(t) or t.strip() == "FirstName LastName":
            is_headers = False
            was_headers = True
        elif t.strip() in header_start:
            is_headers = True
        elif is_headers:
            continue
        elif is_end(t):
            break
        elif was_headers and not t:
            was_headers = False
        else:
            was_headers = False
            cleaned.append(t)
    return cleaned

def splitter():
    text = ... #splitlines, list
    text = clean(text)
    return None

if __name__ == "__main__":
    text = Path("data/letters/0000000000-24-006745.txt").read_text(encoding="utf-8").splitlines()
    for t in clean(text):
        print(t)