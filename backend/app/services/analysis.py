import re

MODALS = {"may", "must", "shall", "should", "can", "cannot", "will", "required"}
HIGH_TERMS = {"penalty", "termination", "liability", "breach", "confidential", "personal data", "privacy", "mandatory"}
MEDIUM_TERMS = {"approval", "procedure", "submit", "deadline", "eligibility", "reimbursement"}

def analyze_finding(item):
    old = (item.get("old") or {}).get("text", "")
    new = (item.get("new") or {}).get("text", "")
    combined = (old + " " + new).lower()
    reasons = []
    score = 10.0
    if item["type"] in ("added", "deleted"):
        score += 20
        reasons.append("A provision was added or removed.")
    if any(x in combined for x in HIGH_TERMS):
        score += 35
        reasons.append("Contains a potentially high-impact compliance, privacy or liability term.")
    if any(x in combined for x in MEDIUM_TERMS):
        score += 15
        reasons.append("Touches a process, approval, eligibility or deadline.")
    old_modals = set(re.findall(r"\b(?:may|must|shall|should|can|cannot|will|required)\b", old.lower()))
    new_modals = set(re.findall(r"\b(?:may|must|shall|should|can|cannot|will|required)\b", new.lower()))
    if old_modals != new_modals:
        score += 25
        reasons.append("Modal or obligation language changed.")
    if (" not " in f" {old.lower()} ") != (" not " in f" {new.lower()} "):
        score += 30
        reasons.append("Negation changed; meaning may be reversed.")
    old_nums = re.findall(r"\b\d+(?:\.\d+)?\s*(?:days?|months?|years?|%|percent)?", old.lower())
    new_nums = re.findall(r"\b\d+(?:\.\d+)?\s*(?:days?|months?|years?|%|percent)?", new.lower())
    if old_nums != new_nums and (old_nums or new_nums):
        score += 20
        reasons.append("A numeric value, date-like value or time period changed.")
    if item["type"] == "unchanged":
        score = 0
        reasons = ["No detected textual change."]
    score = min(100, score)
    level = "High" if score >= 65 else "Medium" if score >= 35 else "Low"
    groups = []
    if any(x in combined for x in ("employee", "staff", "leave", "reimbursement", "hr")):
        groups += ["Employees", "HR"]
    if any(x in combined for x in ("customer", "refund", "client")):
        groups += ["Customers", "Customer Support"]
    if any(x in combined for x in ("finance", "payment", "claim", "cost", "invoice")):
        groups += ["Finance"]
    if any(x in combined for x in ("data", "privacy", "security", "confidential")):
        groups += ["IT / Security", "Compliance"]
    if not groups:
        groups = ["Relevant policy owner", "Affected department (review required)"]
    impact = (
        "The revised provision may change obligations, process timing or stakeholder responsibilities. "
        "Review the cited old and new wording before operational adoption."
    )
    if old_modals != new_modals:
        impact = "The obligation or permission expressed by the clause appears to have changed."
    if old_nums != new_nums and (old_nums or new_nums):
        impact += " Numeric or time-period values differ and should be verified."
    recommendation = "Notify affected stakeholders, update internal guidance and obtain policy-owner approval."
    return {
        "risk_score": round(score, 1),
        "risk_level": level,
        "reasons": reasons,
        "affected_groups": sorted(set(groups)),
        "impact": impact,
        "recommendation": recommendation,
        "semantic_changed": item["type"] not in ("unchanged", "moved") or old_modals != new_modals or old_nums != new_nums
    }
