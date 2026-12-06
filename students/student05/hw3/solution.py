
"""Homework 3 - Vigenere and Kasiski.

Copy this file to students/studentXX/hw3/solution.py
Keep the function names and parameters exactly as they are.
All texts are uppercase A-Z only, with no spaces.
"""

from pathlib import Path
from collections import Counter
from math import gcd


def load_ciphertext(path=None):
    """Read hw3.txt and return the ciphertext as one string of letters."""
    path = Path(path) if path else Path(__file__).with_name("hw3.txt")
    lines = [line.strip() for line in path.read_text(encoding="utf-8").splitlines()]
    return "".join(line for line in lines if line and not line.startswith("#"))


def encrypt(plaintext: str, key: str) -> str:
    """Vigenere encryption."""
    if not key:
        raise ValueError("Key cannot be empty")

    result = []

    for i, char in enumerate(plaintext):
        p = ord(char) - ord("A")
        k = ord(key[i % len(key)]) - ord("A")
        result.append(chr((p + k) % 26 + ord("A")))

    return "".join(result)


def decrypt(ciphertext: str, key: str) -> str:
    """The inverse of encrypt."""
    if not key:
        raise ValueError("Key cannot be empty")

    result = []

    for i, char in enumerate(ciphertext):
        c = ord(char) - ord("A")
        k = ord(key[i % len(key)]) - ord("A")
        result.append(chr((c - k) % 26 + ord("A")))

    return "".join(result)


def find_repeats(ciphertext: str, length: int = 3) -> dict[str, list[int]]:
    """Find repeated sequences and return all their starting positions."""
    if length <= 0:
        raise ValueError("Length must be positive")

    positions = {}

    for i in range(len(ciphertext) - length + 1):
        sequence = ciphertext[i:i + length]
        positions.setdefault(sequence, []).append(i)

    return {
        sequence: indexes
        for sequence, indexes in positions.items()
        if len(indexes) >= 2
    }


def guess_key_length(ciphertext: str, max_length: int = 12) -> int:
    """Estimate the shortest likely key length using index of coincidence."""

    def index_of_coincidence(text):
        n = len(text)

        if n < 2:
            return 0

        counts = Counter(text)

        return sum(
            count * (count - 1)
            for count in counts.values()
        ) / (n * (n - 1))

    if len(ciphertext) < 4:
        return 2

    scores = {}

    for length in range(2, min(max_length, len(ciphertext) // 2) + 1):
        columns = [
            ciphertext[i::length]
            for i in range(length)
        ]

        column_scores = [
            index_of_coincidence(column)
            for column in columns
            if len(column) >= 2
        ]

        scores[length] = (
            sum(column_scores) / len(column_scores)
            if column_scores else 0
        )

    if not scores:
        return 2

    # Prefer shorter lengths when their scores are nearly identical.
    best_length = max(scores, key=scores.get)
    best_score = scores[best_length]

    for length in sorted(scores):
        if scores[length] >= best_score - 0.008:
            return length

    return best_length


def recover_key(ciphertext: str, key_length: int) -> str:
    """Recover the Vigenere key using chi-squared frequency analysis."""

    english_frequencies = [
        0.08167, 0.01492, 0.02782, 0.04253, 0.12702,
        0.02228, 0.02015, 0.06094, 0.06966, 0.00153,
        0.00772, 0.04025, 0.02406, 0.06749, 0.07507,
        0.01929, 0.00095, 0.05987, 0.06327, 0.09056,
        0.02758, 0.00978, 0.02360, 0.00150, 0.01974,
        0.00074
    ]

    if key_length <= 0:
        raise ValueError("Key length must be positive")

    key = []

    for i in range(key_length):
        column = ciphertext[i::key_length]
        n = len(column)

        if n == 0:
            raise ValueError("Key length is too large")

        best_shift = 0
        best_score = float("inf")

        for shift in range(26):
            counts = [0] * 26

            for char in column:
                decrypted = (ord(char) - ord("A") - shift) % 26
                counts[decrypted] += 1

            score = 0

            for j in range(26):
                expected = english_frequencies[j] * n

                if expected > 0:
                    score += (counts[j] - expected) ** 2 / expected

            if score < best_score:
                best_score = score
                best_shift = shift

        key.append(chr(best_shift + ord("A")))

    return "".join(key)


def break_cipher(ciphertext: str) -> tuple[str, str]:
    """Full attack with no hints. Returns (key, plaintext)."""
    key_length = guess_key_length(ciphertext)
    key = recover_key(ciphertext, key_length)
    plaintext = decrypt(ciphertext, key)

    return key, plaintext


if __name__ == "__main__":
    key, plaintext = break_cipher(load_ciphertext())
    print("key:", key)
    print(plaintext[:200])
