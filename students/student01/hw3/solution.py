"""Homework 3 - Vigenere and Kasiski."""
from pathlib import Path
import math


ABC = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
FREQ = [0.08167, 0.01492, 0.02782, 0.04253, 0.12702, 0.02228,
        0.02015, 0.06094, 0.06966, 0.00153, 0.00772, 0.04025,
        0.02406, 0.06749, 0.07507, 0.01929, 0.00095, 0.05987,
        0.06327, 0.09056, 0.02758, 0.00978, 0.02360, 0.00150,
        0.01974, 0.00074]


def load_ciphertext(path=None):
    path = Path(path) if path else Path(__file__).with_name("hw3.txt")
    lines = [line.strip() for line in path.read_text(encoding="utf-8").splitlines()]
    return "".join(line for line in lines if line and not line.startswith("#"))


def encrypt(plaintext: str, key: str) -> str:
    return "".join(
        ABC[(ABC.index(c) + ABC.index(key[i % len(key)])) % 26]
        for i, c in enumerate(plaintext)
    )


def decrypt(ciphertext: str, key: str) -> str:
    return "".join(
        ABC[(ABC.index(c) - ABC.index(key[i % len(key)])) % 26]
        for i, c in enumerate(ciphertext)
    )


def find_repeats(ciphertext: str, length: int = 3) -> dict[str, list[int]]:
    positions = {}
    for i in range(len(ciphertext) - length + 1):
        seq = ciphertext[i:i + length]
        positions.setdefault(seq, []).append(i)
    return {seq: pos for seq, pos in positions.items() if len(pos) >= 2}


def english_score(text: str) -> float:
    counts = [0] * 26
    for c in text:
        if c in ABC:
            counts[ABC.index(c)] += 1
    n = sum(counts)
    if not n:
        return -1e9
    score = 0.0
    for i, count in enumerate(counts):
        observed = count / n
        score -= (observed - FREQ[i]) ** 2 / FREQ[i]
    return score


def guess_key_length(ciphertext: str, max_length: int = 12) -> int:
    common = ("TH HE IN ER AN RE ON AT EN ND TI ES OR TE OF ED IS IT "
              "AL AR ST TO NT NG SE HA AS OU IO LE VE CO ME DE HI RI "
              "RO IC NE EA RA CE LI CH LL BE MA SI OM UR").split()
    common_set = set(common)
    candidates = []
    for length in range(2, max_length + 1):
        key = recover_key(ciphertext, length)
        plain = decrypt(ciphertext, key)
        score = sum(2 for i in range(len(plain) - 1) if plain[i:i + 2] in common_set)
        score += english_score(plain) * 20
        candidates.append((score, length))
    best_score = max(score for score, _ in candidates)
    close = [length for score, length in candidates if score >= best_score - 0.5]
    return min(close)


def recover_key(ciphertext: str, key_length: int) -> str:
    key = []
    for col in range(key_length):
        column = ciphertext[col::key_length]
        best_shift = 0
        best_score = -1e9
        for shift in range(26):
            plain = "".join(ABC[(ABC.index(c) - shift) % 26] for c in column)
            counts = [plain.count(c) for c in ABC]
            n = len(plain)
            chi = sum(
                ((counts[i] - n * FREQ[i]) ** 2) / (n * FREQ[i])
                for i in range(26)
            )
            if -chi > best_score:
                best_score = -chi
                best_shift = shift
        key.append(ABC[best_shift])
    return "".join(key)


def break_cipher(ciphertext: str) -> tuple[str, str]:
    best = None
    for length in range(2, 13):
        key = recover_key(ciphertext, length)
        plain = decrypt(ciphertext, key)
        score = english_score(plain)
        if best is None or score > best[0]:
            best = (score, key, plain)
    return best[1], best[2]


if __name__ == "__main__":
    key, plaintext = break_cipher(load_ciphertext())
    print("key:", key)
    print(plaintext[:200])
