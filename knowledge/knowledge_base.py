import json
from pathlib import Path


class KnowledgeBase:
    def __init__(self, path: str):
        self.path = Path(path)
        self.data = json.loads(self.path.read_text(encoding="utf-8"))

    def query(self, question: str):
        q = question.lower()

        for entity, attributes in self.data.items():
            entity_lower = entity.lower()
            if entity_lower not in q:
                continue

            attribute = None
            if "capital" in q:
                attribute = "capital"
            elif "currency" in q:
                attribute = "currency"
            elif "continent" in q:
                attribute = "continent"
            elif "language" in q:
                attribute = "official_language"

            if attribute and attribute in attributes:
                return {
                    "entity": entity,
                    "attribute": attribute,
                    "value": attributes[attribute]
                }

        return None
