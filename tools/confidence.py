class ConfidenceChecker:
    def __init__(self):
        self.uncertain_phrases = [
            "i don't know",
            "i am not sure",
            "i'm not sure",
            "no information",
            "cannot determine",
            "unknown",
        ]
    def is_uncertain(self,answer:str) -> bool:
        answer = answer.lower()
        return any(phrase in answer for phrase in self.uncertain_phrases)
    