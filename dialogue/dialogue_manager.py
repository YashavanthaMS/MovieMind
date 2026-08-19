from .intent import detect_intent


class DialogueManager:
    def __init__(self, retriever, extractor, knowledge):
        self.retriever = retriever
        self.extractor = extractor
        self.knowledge = knowledge
        self.reset()

    def reset(self):
        self.history = []
        self.last_entity = None
        self.last_passage = None

    def _resolve_follow_up(self, query):
        if self.last_entity:
            replacements = {
                "it": self.last_entity,
                "its": f"{self.last_entity}'s",
                "he": self.last_entity,
                "she": self.last_entity
            }
            words = query.split()
            resolved = []
            for word in words:
                key = word.lower().strip("?.!,")
                resolved.append(replacements.get(key, word))
            return " ".join(resolved)
        return query

    def answer(self, query):
        intent = detect_intent(query)

        if intent == "greeting":
            answer = "Hello! How can I help you?"
            result = self._result(answer, intent, "dialogue", 1.0)

        elif intent == "goodbye":
            answer = "Goodbye! Have a great day."
            result = self._result(answer, intent, "dialogue", 1.0)

        elif intent == "thanks":
            answer = "You're welcome!"
            result = self._result(answer, intent, "dialogue", 1.0)

        else:
            resolved_query = self._resolve_follow_up(query)

            kb_result = self.knowledge.query(resolved_query)
            if kb_result:
                entity = kb_result["entity"]
                self.last_entity = entity
                answer = (
                    f"The {kb_result['attribute'].replace('_', ' ')} of "
                    f"{entity} is {kb_result['value']}."
                )
                result = self._result(answer, "knowledge_question", "knowledge_base", 1.0)

            else:
                retrieved = self.retriever.retrieve(resolved_query, top_k=3)
                best = retrieved[0] if retrieved else None

                if best and best["score"] > 0.05:
                    answer = self.extractor.extract(resolved_query, best["passage"])
                    confidence = self.extractor.confidence(
                        resolved_query, best["passage"], best["score"]
                    )
                    self.last_passage = best["passage"]

                    # Store a useful entity when possible.
                    if answer and answer != best["passage"]:
                        self.last_entity = answer

                    result = self._result(
                        answer, "factoid_question", "document_retrieval",
                        confidence, best["passage"]
                    )
                else:
                    result = self._result(
                        "I couldn't find enough information to answer that. "
                        "Try asking the question in a more specific way.",
                        intent,
                        "fallback",
                        0.0
                    )

        self.history.append({"user": query, "assistant": result["answer"]})
        return result

    @staticmethod
    def _result(answer, intent, source, confidence, passage=None):
        result = {
            "answer": answer,
            "intent": intent,
            "source": source,
            "confidence": round(float(confidence), 3)
        }
        if passage:
            result["passage"] = passage
        return result
