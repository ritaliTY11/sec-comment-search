# SEC Comment Precedent Search

Paste a paragraph from a company's financial disclosure and see the most similar comments the SEC has made to other companies.

Staff at the US Securities and Exchange Commission (SEC) review companies' filings and send letters asking for changes. These letters are public, but it is hard to find the ones that match a particular paragraph. This project turns the letters into a searchable set of individual comments, each linked to its original letter.

It focuses on comments about Management's Discussion and Analysis (MD&A), the section where management explains the company's results.

**What it does not do:** it does not predict whether the SEC would comment, judge whether a paragraph is legal, or give legal advice.

## Status

In progress. Started in December 2026.

| Part | State |
|---|---|
| Download letters from EDGAR, the SEC's public filing site | Working: 50 letters from 50 companies, 2020 to 2024 |
| Split letters into comments and mark the MD&A ones | Working: 165 comments, 119 about MD&A |
| Search by shared words (TF-IDF) | Working |
| Search by meaning (pretrained language model) | Next |
| Predict the type of request, such as "quantify each factor" | Planned |
| Accuracy test and demo page | Planned |

## How it works

```
download.py       EDGAR search  ->  data/letters/*.txt and data/log.csv
splitter.py       one letter    ->  separate comments, each marked MD&A or other
comment_saver.py  all letters   ->  data/comment_log.csv, one row per comment
search.py         a paragraph   ->  up to 5 closest MD&A comments
```

- **Splitting** follows rules written after reading sample letters: where a comment starts and ends, and which heading it falls under. They are in [docs/DECISIONS.md](docs/DECISIONS.md).
- **Searching** turns each comment into a TF-IDF vector, which gives more weight to rarer words, and ranks comments by cosine similarity to the pasted paragraph. Comments that share no words with it are left out.

## Run it

You need Python 3.12 or newer. The commands are for Mac or Linux.

1. Get the code and install the two libraries:

   ```
   git clone https://github.com/ritaliTY11/sec-comment-search.git
   cd sec-comment-search
   python3 -m venv .venv
   source .venv/bin/activate
   pip install requests scikit-learn
   ```

2. The SEC asks automated scripts to identify themselves. Create a file named `.env` containing only this line, with your own details inside the quotes:

   ```
   SEC_USER_AGENT="Your Name your.email@example.com"
   ```

   Git ignores this file, so it is not uploaded.

3. Download the letters, then build the table of comments:

   ```
   python download.py
   python comment_saver.py
   ```

   The download waits one second before each letter and skips letters it already has.

4. Search. Replace the example paragraph with your own:

   ```
   python -c '
   from search import search
   for r in search("Revenue increased 12% due to higher prices, partly offset by lower volumes."):
       print(round(r["score"], 2), r["company"], r["date"], r["url"])
       print(r["comment"], "\n")
   '
   ```

The search runs on your computer and does not save what you paste. Even so, do not paste confidential information.

## Known limits

- **Small collection.** All 50 letters are about annual reports (Form 10-K). Letters about US public offerings (Form S-1) are not included yet.
- **Word matching only.** "Increase" and "increased" count as different words.
- **It compares your paragraph with SEC comments,** not with the paragraphs the SEC was commenting on.
- **No accuracy figure yet.** Scores rank the results. They are not probabilities.
- **Two comments are garbled,** because the SEC's own text versions of those letters are garbled.

## Use of AI

I designed the parsing rules and wrote the download, table-building and search scripts, using Claude for explanations and code review. Claude wrote the first draft of the comment-splitting function from my rules, and I corrected and extended it. Claude also drafted this README.

## Source

The letters come from [SEC EDGAR](https://www.sec.gov/edgar/search/). Each search result links to its original letter.
