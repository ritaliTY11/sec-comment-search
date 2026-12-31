from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
from pathlib import Path
import hashlib
import csv

comment_log_path = Path("data/comment_log.csv")
embeddings_path = Path("data/comment_embeddings.npz")
model_name = "all-MiniLM-L6-v2"

def is_current(fp) -> bool:
    """
    check if the logged comments have been encoded by the same model
    """
    if not embeddings_path.exists():
        return False
    with np.load(embeddings_path) as data:
        return fp == str(data["fingerprint"])

def encoding_comments(model) -> None:
    """
    encode and hash the version of model used + raw comments
    (re)write both in data/comment_embeddings.npz
    """
    with open(comment_log_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        comments = [r["comment"] for r in reader if r["is_mdna"] == "Y"]
    version = "\n".join([model_name] + comments)
    fg = hashlib.sha256(version.encode("utf-8")).hexdigest()
    if not is_current(fg):
        np.savez(embeddings_path, 
                embeddings=model.encode(comments), fingerprint=fg)

def search_query(model, query) -> list[dict[str, str]]:
    """
    encode a query and return logged comments with top 5 cosine scores
    """
    encoded_query = model.encode([query])
    with open(comment_log_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        info = [r for r in reader if r["is_mdna"] == "Y"]
    with np.load(embeddings_path) as data:
        embeddings = data["embeddings"]
    scores = cosine_similarity(embeddings, encoded_query).ravel()
    desc_indices = np.argsort(scores)[::-1]
    match_info = [info[i] | {"score":scores[i]} for i in desc_indices[:5]]
    return match_info

if __name__ == "__main__":
    model = SentenceTransformer(model_name)
    encoding_comments(model)
    res = search_query(model, "Please quantify the influence of")
    for r in res:
        print(r["score"])