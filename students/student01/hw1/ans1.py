
import re

def english_score(text):
    common_words = {
        "the", "a", "an", "and", "is", "are", "was",
        "were", "in", "on", "at", "to", "of", "for",
        "with", "that", "this", "it", "he", "she",
        "they", "we", "you", "i", "have", "has",
        "not", "but", "as", "be", "by", "from",
        "or", "will", "can", "do", "what", "when",
        "there", "their", "about", "which", "who"
    }

    words = re.findall(r"[a-zA-Z]+", text.lower())

    if not words:
        return 0

    english_words = sum(1 for word in words if word in common_words)

    score = english_words / len(words) * 100

    return score
