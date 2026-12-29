import re
from pathlib import Path
from datetime import datetime

ENDING = ("We remind you", "In closing", "Please contact", "You may contact")

def is_page_num(s: str) -> bool:
    """check if given string is a header page number"""
    s = s.strip()
    match = re.fullmatch(r"Page \d+", s)
    if not match:
        return False
    return True

def is_date(s: str) -> bool:
    """check if given string is a header date"""
    s = s.strip()
    try:
        dt = datetime.strptime(s, "%B %d, %Y")
        return True
    except ValueError:
        return False

def is_end(s: str) -> bool:
    s = s.strip()
    return s.startswith(ENDING)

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
            #cleaned.append(None) # explicitly mark end of letter
            break
        elif was_headers and not t:
            was_headers = False
        else:
            was_headers = False
            cleaned.append(t)
    return cleaned

# --- splitter (following docs/DECISIONS.md) ---

# Headings that mean the MD&A part is over. Extend this list by hand.
MAJOR_HEADINGS_PATTERNS = (r"Risk Factors", r"Business$", r"Notes to", r"Item",
                           r"Form", r"Exhibits", r"Signatures", 
                           r"Segment Information", r"Note \d+", r"\d+\.", 
                           r"Consolidated (Financial|Statements|Balance)")

def indent(s: str) -> int:
    """return the number of spaces at the start of a line"""
    return len(s) - len(s.lstrip())

def match_start(line: str, expected: int):
    """
    rule 3: a number and a period, a wide gap, and the number we expect next
    return a match with group 2 = the text after the gap, or None
    """
    match = re.match(r"\s*(\d+)\.\s{2,}(\S.*)", line)
    if match and int(match.group(1)) == expected:
        return match
    return None

def is_heading(line: str, next_line: str, edge: int) -> bool:
    """
    rule 4: starts at the left edge with a capital, a number or a bracket,
    and the next line is not indented. "Left edge" means before column `edge`.
    """
    if indent(line) >= edge or not re.match(r"[A-Z0-9(]", line.strip())\
         or line.strip().endswith("."):
        return False
    return indent(next_line) < edge

def update_mdna(line: str, in_mdna: bool) -> bool:
    """rule 2: return whether we are in MD&A after reading this heading line"""
    line = line.strip()
    if "Discussion and Analysis" in line:
        return True
    if any(re.match(p, line) for p in MAJOR_HEADINGS_PATTERNS)\
        or re.match(r"\d+\. ", line):
        return False
    return in_mdna      # a smaller heading changes nothing

def splitter(text: list) -> list:
    """return one dict per comment: number, is_mdna, text"""
    lines = clean(text)
    comments = []
    current = None      # the comment we are inside, or None between comments
    in_mdna = False
    edge = 0
    for i, line in enumerate(lines):
        if not line.strip():
            continue
        next_line = lines[i + 1] if i + 1 < len(lines) else ""
        start = match_start(line, len(comments) + 1) 
        if start:
            current = {"number": len(comments) + 1, "is_mdna": in_mdna,
                       "text": start.group(2)}
            comments.append(current)
            # page 1 indents headings by 7 and comments by much more
            edge = min(start.start(2), 8)
        elif current and not is_heading(line, next_line, edge):
            current["text"] += " " + line.strip()
        else:
            current = None
            in_mdna = update_mdna(line, in_mdna)
    return comments

if __name__ == "__main__":
    for path in sorted(Path("data/letters").glob("*.txt")):
        text = path.read_text(encoding="utf-8").splitlines()
        print("=====", path.name)
        for c in splitter(text):
            print(c["number"], "MD&A" if c["is_mdna"] else "other", "|", c["text"])
