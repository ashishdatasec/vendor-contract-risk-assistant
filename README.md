# Agentic AI Vendor / Contract Risk Review Assistant

**Learning project, built with AI assistance.**

**Live demo:** https://vendor-contract-risk-assistant-uzkwkqrq3jyxjiv8cge9jf.streamlit.app

An Agentic AI system that reviews vendor contracts against a standard clause library and flags risks — built and delivered as an Agile program, run by a Delivery Manager (me), with an AI coding assistant as the "dev team."

My role: Agile Delivery Manager — owned business case, backlog, sprint planning, quality gates, UAT, and stakeholder reporting for this end-to-end delivery. I did not write the code myself; I directed and reviewed it, the same way a Delivery Manager works with any engineering team.

## What this project demonstrates

- Agile / Scrum delivery management — 2 sprints, full PM artifact trail, retros, UAT, defect management
- Agentic AI — a 4-agent pipeline where each agent has a distinct job and output feeds the next
- RAG (Retrieval-Augmented Generation) — contract clauses are matched against a reference library using vector similarity search, not just raw LLM guesswork
- Real QA discipline — 2 genuine bugs were found during testing and fixed (documented below, not hidden)

## What the system does

1. You upload a vendor contract
1. Agent 1 (Extractor) pulls out each clause
1. Agent 2 (RAG Retriever) searches a standard clause library (SLA, liability, renewal, penalty, data protection, payment, indemnification terms) for the closest match to each clause
1. Agent 3 (Risk Analyzer) compares the two and flags deviations as High / Medium / Low risk, with a plain-English reason
1. Agent 4 (Report Drafter) compiles everything into a stakeholder-ready report

Example output: see Vendor_Contract_Risk_Report.docx

## Try it yourself

```bash
pip install -r requirements.txt
streamlit run app.py
```

Then upload `sample_contract.txt` or `sample_contract_2.txt` and click "Run risk review."

## Project delivery trail (PM artifacts)

Everything a Delivery Manager would produce on a real program, all included in this repo:

| Artifact | What it shows |
|---|---|
| Day1_Business_Case_Architecture.docx | Problem statement, objective, 4-agent architecture |
| Day2_Product_Backlog.xlsx | Epics, user stories, acceptance criteria, MoSCoW prioritization |
| Day3_Sprint1_Plan.docx | Sprint 1 scope, Definition of Done, task breakdown |
| Day6_Sprint1_Retro_Sprint2_Plan.docx | Retro (what went well/didn't), Sprint 2 plan |
| Day9_UAT_Test_Log.docx | Test cases, 2 real defects found + fixed, sign-off |
| Vendor_Contract_Risk_Report.docx | Sample AI-generated output, Contract #1 |
| Vendor_Contract_Risk_Report_2.docx | Sample AI-generated output, Contract #2 (UAT test) |

## Real issues found during delivery (nothing hidden)

Being transparent about this because it's the actual PM story — finding and managing issues is the job:

- Retrieval accuracy limitation: Used TF-IDF (keyword-based matching) instead of true AI embeddings, because the sandboxed dev environment couldn't download embedding models. TF-IDF got 7-8/8 test queries right but is weaker on clauses with low word overlap (e.g. "encryption" vs "data protection"). Documented as a Sprint 1 retro item with a clear upgrade path (swap in sentence-transformers or OpenAI embeddings).
- Bug — substring matching error: A "Termination" clause was wrongly matched to a "Term/Renewal" rule because "term" is a substring of "Termination." Found in Sprint 2 testing, fixed, re-verified.
- Bug — missing-clause blind spot: A contract with no delay-penalty clause at all was initially marked "Low risk" instead of flagging the gap. Found during Day 9 UAT on a second test contract, fixed, re-verified.

## Architecture

```
Contract (PDF/text)
   -> Agent 1: Extractor        (parses clauses)
   -> Agent 2: RAG Retriever    (matches against clause_library.json using TF-IDF vector search)
   -> Agent 3: Risk Analyzer    (flags deviations, assigns risk level)
   -> Agent 4: Report Drafter   (compiles final report)
```

## Tech stack

Python, Streamlit (UI), scikit-learn (TF-IDF vectorization — swap-in ready for ChromaDB + sentence-transformers/OpenAI embeddings), python-docx (report generation)

## Repo structure

```
app.py                          - Streamlit UI, wires all 4 agents
agent1_extractor.py             - Agent 1 standalone
agent2_3_retriever_analyzer.py  - Agents 2 & 3 standalone
clause_library.json             - Standard reference clauses (the RAG knowledge base)
sample_contract.txt             - Test contract #1
sample_contract_2.txt           - Test contract #2 (used for UAT)
Day1_Business_Case_Architecture.docx    - PM artifact
Day2_Product_Backlog.xlsx               - PM artifact
Day3_Sprint1_Plan.docx                  - PM artifact
Day6_Sprint1_Retro_Sprint2_Plan.docx    - PM artifact
Day9_UAT_Test_Log.docx                  - PM artifact
Vendor_Contract_Risk_Report.docx        - Sample output
Vendor_Contract_Risk_Report_2.docx      - Sample output
```

## About me

Ashish Kumar Jha. I lead cyber security projects and help companies use AI in a controlled, auditable way. 12+ years in IT, security and project delivery. PMP, SAFe 6.0 Agilist, ISO/IEC 42001 Lead Auditor and Lead Implementer.

[LinkedIn](https://www.linkedin.com/in/infosecashish)
