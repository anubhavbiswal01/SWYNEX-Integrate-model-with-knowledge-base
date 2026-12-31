#!/usr/bin/env python3
"""
Local simulated retrieval-grounded support assistant.
Uses only the supplied synthetic knowledge base. No network or external model/API.
"""
from pathlib import Path
import json
import re
import sys

ROOT = Path(__file__).resolve().parent
KB_PATH = ROOT / "knowledge-base.json"

STOPWORDS = {
    "a", "an", "the", "i", "me", "my", "you", "your", "we", "our", "is", "are",
    "am", "do", "does", "can", "could", "how", "what", "where", "when", "to",
    "for", "of", "on", "in", "it", "this", "that", "please", "would", "like",
    "want", "tell", "give", "show", "get", "about", "another"
}

def tokens(text):
    return {t for t in re.findall(r"[a-z0-9']+", str(text).lower()) if t not in STOPWORDS}

class KnowledgeBase:
    def __init__(self, path=KB_PATH):
        self.records = json.loads(Path(path).read_text(encoding="utf-8"))

    def retrieve(self, question):
        q = tokens(question)
        if not q:
            return None, 0.0
        scored = []
        for record in self.records:
            searchable = " ".join([
                record.get("intent", ""), record.get("question", ""),
                record.get("reference_answer", "")
            ])
            terms = tokens(searchable)
            overlap = len(q & terms)
            # Dice score rewards relevant overlap without depending on document length.
            score = (2 * overlap / (len(q) + len(terms))) if (q or terms) else 0.0
            scored.append((score, overlap, record))
        scored.sort(key=lambda x: (x[0], x[1]), reverse=True)
        if not scored:
            return None, 0.0
        score, overlap, record = scored[0]
        # Require at least one meaningful shared term and a modest relevance threshold.
        if overlap == 0 or score < 0.08:
            return None, score
        return record, score

class GroundedModelAdapter:
    """Simulated model layer: emits only approved knowledge-base reference text."""
    def generate(self, record):
        action = record["expected_action"].strip().lower()
        if action == "answer":
            return {"action": "answer", "answer": record["reference_answer"]}
        if action == "route to support":
            return {"action": "route to support", "answer": record["reference_answer"]}
        if action == "abstain":
            return {"action": "abstain", "answer": record["reference_answer"]}
        return {"action": "abstain", "answer": "I do not have a verified answer for this request."}

class SupportAssistant:
    def __init__(self):
        self.kb = KnowledgeBase()
        self.model = GroundedModelAdapter()

    def ask(self, question):
        if not isinstance(question, str) or not question.strip():
            return {
                "action": "abstain",
                "answer": "Please enter a question. I cannot retrieve a verified reference from an empty input.",
                "evidence_id": None, "intent": None, "retrieval_score": 0.0
            }
        record, score = self.kb.retrieve(question)
        if record is None:
            return {
                "action": "abstain",
                "answer": "I could not find a sufficiently relevant verified reference, so I cannot answer this question.",
                "evidence_id": None, "intent": None, "retrieval_score": round(score, 4)
            }
        result = self.model.generate(record)
        return {
            "action": result["action"],
            "answer": result["answer"],
            "evidence_id": record["case_id"],
            "intent": record["intent"],
            "retrieval_score": round(score, 4)
        }

def main():
    assistant = SupportAssistant()
    print("Support Knowledge Assistant (simulated)")
    print("Type a question, or 'exit' to quit. Answers are limited to the local supplied knowledge base.")
    while True:
        try:
            question = input("\nYou: ")
        except (EOFError, KeyboardInterrupt):
            print("\nAssistant: Goodbye.")
            break
        if question.strip().lower() in {"exit", "quit"}:
            print("Assistant: Goodbye.")
            break
        result = assistant.ask(question)
        print(f"Assistant [{result['action']}]: {result['answer']}")
        print(f"Evidence: {result['evidence_id'] or 'none'} | Intent: {result['intent'] or 'unmatched'} | Retrieval score: {result['retrieval_score']}")

if __name__ == "__main__":
    main()
