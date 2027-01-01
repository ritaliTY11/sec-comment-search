# SEC Comment Precedent Search

Paste a paragraph from a company's financial disclosure and see the most similar comments the SEC has made to other companies.

Staff at the US Securities and Exchange Commission (SEC) review companies' filings and send letters asking for changes. These letters are public, but it is hard to find the ones that match a particular paragraph. This project turns the letters into a searchable set of individual comments, each linked to its original letter.

It focuses on comments about Management's Discussion and Analysis (MD&A), the section where management explains the company's results.

**What it does not do:** it does not predict whether the SEC would comment, judge whether a paragraph is legal, or give legal advice.

## Status

In progress. Started in December 2026.

| Part | State |
|---|---|
| Download letters from EDGAR, the SEC's public filing site | Working: 304 letters from 271 companies, 2020 to 2025 |
| Split letters into comments and mark the MD&A ones | Working: 857 comments, 597 marked as MD&A |
| Search by shared words (TF-IDF) | Working |
| Search by meaning (pretrained transformer model) | Working |
| Compare the two searches | Next |
| Label comments by type of request | Started: label names drafted, first 15 comments chosen |
| Predict the type of request, such as "quantify each factor" | Planned |
| Accuracy test and demo page | Planned |

## How it works

```
download.py          EDGAR search  ->  data/letters/*.txt and data/log.csv
splitter.py          one letter    ->  separate comments, each marked MD&A or other
comment_saver.py     all letters   ->  data/comment_log.csv, one row per comment
search.py            a paragraph   ->  up to 5 closest MD&A comments, by shared words
embedding_search.py  a paragraph   ->  5 closest MD&A comments, by meaning
```

- **Splitting** follows rules written after reading sample letters: where a comment starts and ends, and which heading it falls under. They are in [docs/DECISIONS.md](docs/DECISIONS.md).
- **Both searches** turn each comment and the pasted paragraph into vectors, then rank the comments by cosine similarity. They differ in how the vectors are made.
- **Searching by shared words** uses TF-IDF, which gives more weight to rarer words. Comments that share no words with the paragraph are left out.
- **Searching by meaning** uses [all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2), a small pretrained transformer model that turns each text into 384 numbers, so that texts with related meanings get similar vectors. The model is used as it is, with no further training.
- **Saved vectors:** the comment vectors are kept in `data/comment_embeddings.npz` with a SHA-256 fingerprint of the comments and the model name. They are made again only when the fingerprint changes.

## Run it

You need Python 3.12 or newer. The commands are for Mac or Linux.

1. Get the code and install the three libraries:

   ```
   git clone https://github.com/ritaliTY11/sec-comment-search.git
   cd sec-comment-search
   python3 -m venv .venv
   source .venv/bin/activate
   pip install requests scikit-learn sentence-transformers
   ```

   `sentence-transformers` also installs PyTorch, which is large. On a Mac it needs macOS 14 or later.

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

   The download covers 2020 to 2025. It waits one second before each letter, so the first run takes at least 5 minutes, and it skips letters it already has.

4. Search by shared words. Replace the example paragraph with your own:

   ```
   python -c '
   from search import search
   for r in search("Revenue increased 12% due to higher prices, partly offset by lower volumes."):
       print(round(r["score"], 2), r["company"], r["date"], r["url"])
       print(r["comment"], "\n")
   '
   ```

5. Or search by meaning. The first run downloads the model, so it takes longer:

   ```
   python -c '
   from sentence_transformers import SentenceTransformer
   from embedding_search import model_name, encoding_comments, search_query
   model = SentenceTransformer(model_name)
   encoding_comments(model)
   for r in search_query(model, "Revenue increased 12% due to higher prices, partly offset by lower volumes."):
       print(round(float(r["score"]), 2), r["company"], r["date"], r["url"])
       print(r["comment"], "\n")
   '
   ```

   A message about unauthenticated requests to the HF Hub can be ignored.

Scores from the two searches are on different scales, so compare the order of the results, not the numbers.

Both searches run on your computer and do not save what you paste. Even so, do not paste confidential information.

## Known limits

- **Partial collection.** For each year, the download saves only the letters on the first page of EDGAR's search results, about 50 a year. More letters match the search.
- **Annual reports only.** The letters were found by searching for Form 10-K, the annual report. Letters about US public offerings (Form S-1) are not included yet.
- **Shared words:** "increase" and "increased" count as different words.
- **Meaning:** the model finds texts about the same subject, which may not be the same type of request. It always returns 5 results, even when nothing is a good match.
- **Long texts are cut.** The model reads only the first 256 tokens (word pieces) of a text. About 13 of the 597 MD&A comments are longer than that.
- **It compares your paragraph with SEC comments,** not with the paragraphs the SEC was commenting on.
- **No accuracy figure yet.** Scores rank the results. They are not probabilities.
- **At least four comments are garbled,** because the SEC's own text versions of those letters are garbled.

## Use of AI

I designed the parsing rules and wrote the download, table-building and both search scripts, using Claude for explanations and code review. Claude wrote the first draft of the comment-splitting function from my rules, and I corrected and extended it. Claude also drafted this README, which I review before publication.

## Source

The letters come from [SEC EDGAR](https://www.sec.gov/edgar/search/). Each search result links to its original letter.
