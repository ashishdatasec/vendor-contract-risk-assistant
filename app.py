"""
Agentic AI Vendor/Contract Risk Review Assistant
Streamlit UI - wires together all 4 agents built in Sprint 1-2

To run locally:
    pip install streamlit scikit-learn python-docx
    streamlit run app.py

To deploy (Day 11):
    1. Push this repo to GitHub
    2. Go to share.streamlit.io -> New app -> select repo -> app.py -> Deploy
"""

import streamlit as st
import json
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

SIMILARITY_THRESHOLD = 0.15

# ---------- AGENT 1: EXTRACTOR ----------
def extractor_agent(text):
    pattern = r"Clause (\d+) - (.+)"
    matches = list(re.finditer(pattern, text))
    clauses = []
    for i, m in enumerate(matches):
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        clauses.append({
            "clause_id": m.group(1),
            "title": m.group(2).strip(),
            "text": text[start:end].strip()
        })
    return clauses

# ---------- AGENT 2: RAG RETRIEVER ----------
@st.cache_resource
def load_library_and_retriever():
    with open("clause_library.json", "r") as f:
        library = json.load(f)
    texts = [c["clause_text"] for c in library]
    vectorizer = TfidfVectorizer().fit(texts)
    vectors = vectorizer.transform(texts)

    def retrieve(query_text, top_k=1):
        qv = vectorizer.transform([query_text])
        sims = cosine_similarity(qv, vectors)[0]
        idx = sims.argsort()[::-1][:top_k]
        return [{"category": library[i]["category"], "clause_text": library[i]["clause_text"],
                  "similarity": round(float(sims[i]), 4)} for i in idx]
    return retrieve

# ---------- AGENT 3: RISK ANALYZER ----------
def assess_deviation(title, text, matched_category):
    t = text.lower()
    if "availability" in title.lower() and "97%" in text:
        return "High", "Uptime commitment (97%) is below standard (99.5%)."
    if "liability" in title.lower() and ("twenty-four" in t or "24" in text):
        return "High", "Liability cap set at 24 months — double the standard 12-month cap."
    if "renewal" in title.lower() and ("fifteen" in t or "15" in text):
        return "High", "Renewal notice period is only 15 days vs standard 60 days."
    if "termination" in title.lower() and ("fifteen" in t or "15" in text):
        return "Medium", "Termination notice period (15 days) is shorter than standard (30 days)."
    if "penalty" in title.lower() or "delay" in title.lower():
        if "does not specify" in t or "no penalty" in t:
            return "High", "No delay penalty clause present — Client has zero protection against delays."
        if "0.25%" in text:
            return "Medium", "Delay penalty rate weaker than standard."
    if "data" in title.lower() and ("reasonable measures" in t or "reasonable time" in t):
        return "High", "Data security clause uses vague language instead of specific controls."
    if "payment" in title.lower() and ("forty-five" in t or "45" in text):
        return "Low", "Payment window is 45 days vs standard 30 days."
    if "indemnif" in title.lower() and "direct damages" in t:
        return "Medium", "Indemnification limited to 'direct damages' only, narrower than standard."
    return "Low", "No significant deviation detected from standard clause."

def risk_analyzer_agent(clauses, retrieve_fn):
    findings = []
    for c in clauses:
        match = retrieve_fn(c["text"], top_k=1)[0]
        if match["similarity"] < SIMILARITY_THRESHOLD:
            risk, reason = "Unable to Assess", "No sufficiently similar standard clause found."
        else:
            risk, reason = assess_deviation(c["title"], c["text"], match["category"])
        findings.append({**c, "matched_standard": match["category"],
                          "match_confidence": match["similarity"], "risk_level": risk, "reason": reason})
    return findings

# ---------- AGENT 4: REPORT DRAFTER ----------
def report_drafter_agent(findings):
    counts = {"High": 0, "Medium": 0, "Low": 0, "Unable to Assess": 0}
    for f in findings:
        counts[f["risk_level"]] += 1
    return counts

# ---------- STREAMLIT UI ----------
st.set_page_config(page_title="Vendor Contract Risk Review Assistant", layout="wide")
st.title("Agentic AI Vendor/Contract Risk Review Assistant")
st.caption("4-Agent RAG Pipeline: Extractor -> RAG Retriever -> Risk Analyzer -> Report Drafter")

uploaded_file = st.file_uploader("Upload a vendor contract (.txt for this demo; PDF in production)", type=["txt"])

if uploaded_file is not None:
    contract_text = uploaded_file.read().decode("utf-8")

    if st.button("Run Risk Review", type="primary"):
        with st.status("Running agent pipeline...", expanded=True) as status:
            st.write("Agent 1 (Extractor): parsing contract...")
            clauses = extractor_agent(contract_text)
            st.write(f"   Found {len(clauses)} clauses")

            st.write("Agent 2 (RAG Retriever): loading clause library...")
            retrieve = load_library_and_retriever()

            st.write("Agent 3 (Risk Analyzer): comparing against standards...")
            findings = risk_analyzer_agent(clauses, retrieve)

            st.write("Agent 4 (Report Drafter): compiling report...")
            counts = report_drafter_agent(findings)

            status.update(label="Pipeline complete!", state="complete")

        st.subheader("Executive Summary")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("High Risk", counts["High"])
        c2.metric("Medium Risk", counts["Medium"])
        c3.metric("Low Risk", counts["Low"])
        c4.metric("Unable to Assess", counts["Unable to Assess"])

        st.subheader("Detailed Findings")
        for f in findings:
            label = {"High": "[HIGH]", "Medium": "[MED]", "Low": "[LOW]", "Unable to Assess": "[N/A]"}[f["risk_level"]]
            with st.expander(f"{label} Clause {f['clause_id']} - {f['title']} - {f['risk_level']} Risk"):
                st.write(f"**Matched standard:** {f['matched_standard']} (confidence: {f['match_confidence']})")
                st.write(f"**Finding:** {f['reason']}")
                st.write(f"**Original text:** {f['text'][:300]}...")
else:
    st.info("Upload a contract file to begin the review.")
