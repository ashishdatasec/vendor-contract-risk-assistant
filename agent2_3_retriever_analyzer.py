import json
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

SIMILARITY_THRESHOLD = 0.15  # below this, we don't trust the match (Sprint 1 retro action item)

def load_library():
    with open("clause_library.json", "r") as f:
        return json.load(f)

def build_retriever(library):
    texts = [c["clause_text"] for c in library]
    vectorizer = TfidfVectorizer().fit(texts)
    vectors = vectorizer.transform(texts)

    def retrieve(query_text, top_k=1):
        qv = vectorizer.transform([query_text])
        sims = cosine_similarity(qv, vectors)[0]
        idx = sims.argsort()[::-1][:top_k]
        return [{"category": library[i]["category"], "clause_text": library[i]["clause_text"], "similarity": round(float(sims[i]), 4)} for i in idx]
    return retrieve

def risk_analyzer_agent(extracted_clauses, retrieve_fn):
    """
    AGENT 3: RISK ANALYZER
    For each extracted clause: retrieve the closest standard clause (via Agent 2 / RAG),
    then apply rule-based deviation checks to assign a risk rating + reason.
    In production this reasoning step would be an LLM call comparing the two texts;
    here we use explicit rule checks so the logic is transparent and auditable.
    """
    findings = []
    for c in extracted_clauses:
        match = retrieve_fn(c["text"], top_k=1)[0]

        if match["similarity"] < SIMILARITY_THRESHOLD:
            risk = "Unable to Assess"
            reason = "No sufficiently similar standard clause found in library (below confidence threshold)."
        else:
            risk, reason = assess_deviation(c["title"], c["text"], match["category"])

        findings.append({
            "clause_id": c["clause_id"],
            "title": c["title"],
            "matched_standard": match["category"],
            "match_confidence": match["similarity"],
            "risk_level": risk,
            "reason": reason
        })
    return findings

def assess_deviation(title, text, matched_category):
    """Rule-based checks per clause type -- simulates what a Risk Analyzer LLM prompt would reason about."""
    t = text.lower()

    if "availability" in title.lower():
        if "97%" in text:
            return "High", "Uptime commitment (97%) is below our standard (99.5%). Also removes service credit for first quarterly breach — unfavorable to Client."
    if "liability" in title.lower():
        if "twenty-four" in t or "24" in text:
            return "High", "Liability cap set at 24 months of fees — double our standard 12-month cap, increasing Client's risk exposure if things go wrong (favorable to Vendor, not Client)."
    if "renewal" in title.lower() or "term and renewal" in title.lower():
        if "fifteen" in t or "15" in text:
            return "High", "Renewal notice period is only 15 days vs our standard 60 days — Client has far less time to decide on non-renewal."
    if "termination" in title.lower():
        if "fifteen" in t or "15" in text:
            return "Medium", "Termination notice period (15 days) is shorter than our standard (30 days)."
    if "penalty" in title.lower() or "delay" in title.lower():
        if "does not specify" in t or "no penalty" in t:
            return "High", "No delay penalty clause present at all — Client has zero contractual protection against Vendor delays. Standard clause requires a 0.5%/week penalty. Missing entirely is a gap, not a minor deviation."
        if "0.25%" in text:
            return "Medium", "Delay penalty rate (0.25%/week, capped 5%) is weaker than our standard (0.5%/week, capped 10%) — less deterrent for Vendor delays."
    if "data" in title.lower() or "security" in title.lower():
        if "reasonable measures" in t or "reasonable time" in t:
            return "High", "Data security clause uses vague language ('reasonable measures', 'reasonable time') instead of our standard's specific controls (encryption) and fixed breach notification window (72 hours)."
    if "payment" in title.lower():
        if "forty-five" in t or "45" in text:
            return "Low", "Payment window is 45 days vs our standard 30 days — extends Client's payable cycle slightly, minor cash flow impact."
    if "indemnif" in title.lower():
        if "direct damages" in t:
            return "Medium", "Indemnification is limited to 'direct damages' only, narrower than our standard's broader indemnity scope (including IP infringement, third-party claims)."

    return "Low", "No significant deviation detected from standard clause."


if __name__ == "__main__":
    library = load_library()
    retrieve = build_retriever(library)

    with open("extracted_clauses.json", "r") as f:
        extracted = json.load(f)

    findings = risk_analyzer_agent(extracted, retrieve)

    print("=== RISK ANALYZER OUTPUT ===\n")
    for f_ in findings:
        print(f"Clause {f_['clause_id']} - {f_['title']}")
        print(f"  Matched standard: {f_['matched_standard']} (confidence: {f_['match_confidence']})")
        print(f"  Risk Level: {f_['risk_level']}")
        print(f"  Reason: {f_['reason']}\n")

    with open("risk_findings.json", "w") as fh:
        json.dump(findings, fh, indent=2)
    print("Saved to risk_findings.json")
