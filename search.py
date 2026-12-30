from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from pathlib import Path
import csv
import numpy as np

def search(query: str) -> list[str]:
    """return top 5 similar comments by tf-idf scores"""
    p = Path("data/comment_log.csv")
    with open(p, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        comments = [r["comment"] for r in reader if r["is_mdna"] == "Y"]
    vectorizer = TfidfVectorizer(token_pattern=r"\b[a-zA-Z]{3,}\b")
    matrix = vectorizer.fit_transform(comments)
    print(matrix.shape)
    print(vectorizer.get_feature_names_out())
    q_vector = vectorizer.transform([query])
    scores = cosine_similarity(matrix, q_vector)
    print(scores.shape)
    desc_indices = np.argsort(scores.ravel())[::-1]
    res = [comments[int(i)] for i in desc_indices[:5]]
    print(res)
    return res
    

if __name__ == "__main__":
    search("Please quantify")

    
