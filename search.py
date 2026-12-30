from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from pathlib import Path
import csv
import numpy as np

tol = 1e-8

def search(query: str) -> list[dict[str, str]]:
    """
    return top 5 similar comments by tf-idf scores
    rebuild the tf-idf model every time
    """
    p = Path("data/comment_log.csv")
    with open(p, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        info = [r for r in reader if r["is_mdna"] == "Y"]
        comments = [i["comment"] for i in info]
    vectorizer = TfidfVectorizer(token_pattern=r"\b[a-zA-Z]{3,}\b")
    matrix = vectorizer.fit_transform(comments)
    q_vector = vectorizer.transform([query])
    scores = cosine_similarity(matrix, q_vector).ravel()
    desc_indices = np.argsort(scores)[::-1]
    match_info = [info[i] | {"score":scores[i]} \
                  for i in desc_indices[:5] if scores[i] >= tol]
    return match_info
    

if __name__ == "__main__":
    res = search("epistemology")
    print(res)

    
