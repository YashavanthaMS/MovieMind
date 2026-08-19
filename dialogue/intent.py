import re


def detect_intent(text: str):
    q = text.lower().strip()

    if re.search(r"\b(hi|hello|hey|good morning|good evening)\b", q):
        return "greeting"

    if re.search(r"\b(bye|goodbye|see you)\b", q):
        return "goodbye"

    if re.search(r"\b(thanks|thank you|thx)\b", q):
        return "thanks"

    if re.search(r"\b(it|he|she|they|that|this|the same)\b", q) and len(q.split()) <= 10:
        return "follow_up"

    if q.endswith("?") or q.startswith(("who ", "what ", "when ", "where ", "which ", "how ")):
        if any(word in q for word in ["capital", "currency", "continent", "language"]):
            return "knowledge_question"
        return "factoid_question"

    return "unknown"
