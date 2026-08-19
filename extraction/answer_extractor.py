import re

try:
    import spacy
except ImportError:
    spacy = None


class AnswerExtractor:
    """Extracts useful factoid answers from a retrieved passage."""

    def __init__(self):
        self.nlp = None
        if spacy:
            try:
                self.nlp = spacy.load("en_core_web_sm")
            except Exception:
                self.nlp = None

    def extract(self, question: str, passage: str):
        q = question.lower().strip()
        p = passage.strip()

        # Direct pattern-based extraction for common factoid question types.
        if q.startswith(("who ", "who was ", "who is ")):
            if any(term in q for term in ("lead actor", "played", "lead role", "star")):
                played_match = re.search(
                    r"([A-Z][A-Za-z'-]*(?:\s+[A-Z][A-Za-z'-]*)*)\s+played\s+"
                    r"(?:the\s+)?(?:[A-Z][A-Za-z'-]+(?:\s+[A-Z][A-Za-z'-]+)*)",
                    p,
                )
                if played_match:
                    return played_match.group(1).strip()

                stars_match = re.search(r"stars\s+(.+?)(?:\.|$)", p, flags=re.I)
                if stars_match:
                    actors = re.split(r",|\band\b", stars_match.group(1))
                    if actors and actors[0].strip():
                        return actors[0].strip()

            if self.nlp:
                doc = self.nlp(p)
                persons = [ent.text for ent in doc.ents if ent.label_ == "PERSON"]
                if persons:
                    return persons[0]

            patterns = [
                r"(?:written by|created by|attributed to|by)\s+([A-Z][A-Za-z .'-]+?)(?:\.|,|$)"
            ]
            for pattern in patterns:
                match = re.search(pattern, p, flags=re.I)
                if match:
                    return match.group(1).strip()

        if q.startswith(("when ", "when was ", "when did ")):
            date_pattern = r"\b(?:\d{1,2}\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4}|\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\.?\s+\d{4}|\d{4})\b"
            match = re.search(date_pattern, p, flags=re.I)
            if match:
                return match.group(0)

        if q.startswith(("where ", "what is the capital", "what's the capital")):
            match = re.search(r"(?:capital of [^ ]+ is|capital is)\s+([A-Z][A-Za-z -]+?)(?:\.|,|$)", p, flags=re.I)
            if match:
                return match.group(1).strip()

        # NER fallback.
        if self.nlp:
            doc = self.nlp(p)
            q_lower = q
            preferred = []
            if q_lower.startswith("where"):
                preferred = ["GPE", "LOC"]
            elif "when" in q_lower:
                preferred = ["DATE"]
            elif q_lower.startswith("who"):
                preferred = ["PERSON"]
            elif "how much" in q_lower:
                preferred = ["MONEY", "QUANTITY"]

            for label in preferred:
                for ent in doc.ents:
                    if ent.label_ == label:
                        return ent.text

        # Sentence-level fallback.
        return p

    def confidence(self, question: str, passage: str, score: float):
        q = question.lower()
        boost = 0.0

        if q.startswith("who") and ("written by" in passage.lower() or "by " in passage.lower()):
            boost += 0.15
        if q.startswith("when") and re.search(r"\b\d{4}\b", passage):
            boost += 0.15

        return round(min(1.0, max(0.0, score + boost)), 3)
