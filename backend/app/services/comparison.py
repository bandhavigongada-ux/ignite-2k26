import re
from difflib import SequenceMatcher
import numpy as np
from scipy.optimize import linear_sum_assignment

_model = None

def _tokens(text):
    return re.findall(r"[a-z0-9]+", (text or "").lower())

def lexical_similarity(a, b):
    ta, tb = set(_tokens(a)), set(_tokens(b))
    if not ta or not tb:
        return 0.0
    jaccard = len(ta & tb) / max(1, len(ta | tb))
    seq = SequenceMatcher(None, a.lower(), b.lower()).ratio()
    return 0.65 * jaccard + 0.35 * seq

def similarities(old, new):
    global _model
    try:
        if _model is None:
            from sentence_transformers import SentenceTransformer
            from sklearn.metrics.pairwise import cosine_similarity
            _model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2", device="cpu")
        a = _model.encode([x["text"] for x in old], normalize_embeddings=True, show_progress_bar=False)
        b = _model.encode([x["text"] for x in new], normalize_embeddings=True, show_progress_bar=False)
        return cosine_similarity(a, b)
    except Exception:
        return np.array([[lexical_similarity(x["text"], y["text"]) for y in new] for x in old], dtype=float)

def align_and_classify(old, new):
    if not old and not new:
        return []
    matrix = similarities(old, new) if old and new else np.zeros((len(old), len(new)))
    matches = {}
    if matrix.size:
        rows, cols = linear_sum_assignment(1.0 - matrix)
        for r, c in zip(rows, cols):
            if matrix[r, c] >= 0.30:
                matches[r] = (c, float(matrix[r, c]))
    used_new = {v[0] for v in matches.values()}
    results = []
    for i, clause in enumerate(old):
        if i not in matches:
            results.append({"type": "deleted", "old": clause, "new": None, "similarity": 0.0})
            continue
        j, score = matches[i]
        newer = new[j]
        same_text = _normalize(clause["text"]) == _normalize(newer["text"])
        same_identifier = _normalize(clause.get("clause_id", "")) == _normalize(newer.get("clause_id", ""))
        if same_text:
            # A preceding insertion/deletion can shift list indexes; only classify as moved
            # when the clause's own identifier/section position changed.
            kind = "unchanged" if same_identifier else "moved"
        elif score >= 0.58:
            kind = "modified"
        else:
            kind = "deleted"
            used_new.discard(j)
            results.append({"type": kind, "old": clause, "new": None, "similarity": score})
            continue
        if kind == "unchanged" and i != j:
            kind = "moved"
        results.append({"type": kind, "old": clause, "new": newer, "similarity": score})
    for j, clause in enumerate(new):
        if j not in used_new:
            results.append({"type": "added", "old": None, "new": clause, "similarity": 0.0})
    return results

def _normalize(text):
    return re.sub(r"\W+", " ", (text or "").lower()).strip()
