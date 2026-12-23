from app.services.analysis import analyze_finding

def test_modal_change_detected():
    result = analyze_finding({
        "type": "modified",
        "old": {"text": "Employees may submit claims within 30 days."},
        "new": {"text": "Employees must submit claims within 15 days."}
    })
    assert result["risk_score"] > 0
    assert result["semantic_changed"] is True
    assert result["risk_level"] in {"Low", "Medium", "High"}

def test_unchanged_low_risk():
    result = analyze_finding({
        "type": "unchanged",
        "old": {"text": "Employees submit claims."},
        "new": {"text": "Employees submit claims."}
    })
    assert result["risk_score"] == 0
