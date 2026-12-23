from app.services.comparison import lexical_similarity

def retrieve_answer(question: str, findings: list):
    candidates = []
    for f in findings:
        for side, text, clause_id, page in [
            ("old", f.old_text, f.clause_id_old, f.old_page),
            ("new", f.new_text, f.clause_id_new, f.new_page)
        ]:
            if text:
                score = lexical_similarity(question, text)
                candidates.append((score, side, text, clause_id, page, f.change_type))
    candidates.sort(reverse=True, key=lambda x: x[0])
    selected = [x for x in candidates[:4] if x[0] > 0.03]
    if not selected:
        return {
            "answer": "I could not find sufficient supporting information in the analyzed policy clauses.",
            "sources": [],
            "notice": "Answer limited to the uploaded documents."
        }
    lines = []
    sources = []
    for score, side, text, clause_id, page, kind in selected:
        lines.append(f"{side.title()} policy ({kind}): {text}")
        sources.append({"version": side, "clause_id": clause_id, "page": page, "relevance": round(score, 3), "text": text})
    answer = "Relevant evidence found in the uploaded policy versions:\n" + "\n".join(lines)
    return {"answer": answer, "sources": sources, "notice": "Evidence retrieval is lexical in this starter build; verify source clauses before acting."}
