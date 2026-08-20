import re
import json

def extractor_agent(file_path):
    """
    AGENT 1: EXTRACTOR
    Reads raw contract text and splits it into structured clauses.
    In production (Claude Code + real PDF), this would use a PDF parser (pdfplumber)
    + an LLM call to clean/structure the text. Here we simulate on a .txt contract
    using pattern-based splitting, which mirrors the same output structure.
    """
    with open(file_path, "r") as f:
        text = f.read()

    # Split on "Clause N - Title" pattern
    pattern = r"Clause (\d+) - (.+)"
    matches = list(re.finditer(pattern, text))

    clauses = []
    for i, m in enumerate(matches):
        clause_num = m.group(1)
        title = m.group(2).strip()
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        body = text[start:end].strip()
        clauses.append({
            "clause_id": clause_num,
            "title": title,
            "text": body
        })
    return clauses


if __name__ == "__main__":
    result = extractor_agent("sample_contract.txt")
    print(f"Extractor Agent: found {len(result)} clauses\n")
    for c in result:
        print(f"Clause {c['clause_id']}: {c['title']}")
        print(f"  -> {c['text'][:80]}...\n")

    with open("extracted_clauses.json", "w") as f:
        json.dump(result, f, indent=2)
    print("Saved to extracted_clauses.json")
