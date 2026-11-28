"""Homework 3 - Vigenere and Kasiski.

Copy this file to  students/studentXX/hw3/solution.py  and fill in the functions.
Keep the function names and parameters exactly as they are: the unit tests call them.
All texts are uppercase A-Z only, with no spaces.
"""
import math
from pathlib import Path

# Standard English letter frequencies (A-Z)
_ENGLISH_FREQ = (
    0.08167, 0.01492, 0.02782, 0.04253, 0.12702, 0.02228, 0.02015,
    0.06094, 0.06966, 0.00153, 0.00772, 0.04025, 0.02406, 0.06749,
    0.07507, 0.01929, 0.00095, 0.05987, 0.06327, 0.09056, 0.02758,
    0.00978, 0.02360, 0.00150, 0.01974, 0.00074,
)
_LOG_ENGLISH_FREQ = tuple(math.log(p) for p in _ENGLISH_FREQ)


def load_ciphertext(path=None):
    """Read hw3.txt and return the ciphertext as one string of letters. (Ready - do not change.)"""
    path = Path(path) if path else Path(__file__).with_name("hw3.txt")
    lines = [l.strip() for l in path.read_text(encoding="utf-8").splitlines()]
    return "".join(l for l in lines if l and not l.startswith("#"))


def _key_shifts(key: str) -> list[int]:
    shifts = [ord(c) - 65 for c in key.upper() if "A" <= c <= "Z"]
    if not shifts:
        raise ValueError("Key must contain at least one letter.")
    return shifts


def _best_shift_and_score(column: list[int]) -> tuple[int, float]:
    counts = [0] * 26
    for x in column:
        counts[x] += 1

    best_shift = 0
    best_score = float("-inf")
    for shift in range(26):
        score = 0.0
        for x, cnt in enumerate(counts):
            if cnt:
                score += cnt * _LOG_ENGLISH_FREQ[(x - shift) % 26]
        if score > best_score:
            best_score = score
            best_shift = shift
    return best_shift, best_score


def encrypt(plaintext: str, key: str) -> str:
    """Vigenere encryption.  encrypt("ATTACKATDAWN", "LEMON") == "LXFOPVEFRNHR" """
    shifts = _key_shifts(key)
    klen = len(shifts)
    out: list[str] = []
    ki = 0
    for ch in plaintext:
        if "A" <= ch <= "Z":
            out.append(chr((ord(ch) - 65 + shifts[ki % klen]) % 26 + 65))
            ki += 1
        elif "a" <= ch <= "z":
            out.append(chr((ord(ch) - 97 + shifts[ki % klen]) % 26 + 97))
            ki += 1
        else:
            out.append(ch)
    return "".join(out)


def decrypt(ciphertext: str, key: str) -> str:
    """The inverse of encrypt."""
    shifts = _key_shifts(key)
    klen = len(shifts)
    out: list[str] = []
    ki = 0
    for ch in ciphertext:
        if "A" <= ch <= "Z":
            out.append(chr((ord(ch) - 65 - shifts[ki % klen]) % 26 + 65))
            ki += 1
        elif "a" <= ch <= "z":
            out.append(chr((ord(ch) - 97 - shifts[ki % klen]) % 26 + 97))
            ki += 1
        else:
            out.append(ch)
    return "".join(out)


def find_repeats(ciphertext: str, length: int = 3) -> dict[str, list[int]]:
    """Every sequence of `length` letters that appears at least twice.

    Returns {sequence: [all start positions, ascending, counted from 0]}.
    """
    if length < 1:
        raise ValueError("length must be at least 1.")
    positions: dict[str, list[int]] = {}
    for i in range(len(ciphertext) - length + 1):
        seq = ciphertext[i : i + length]
        if seq.isascii() and seq.isalpha():
            positions.setdefault(seq, []).append(i)
    return {seq: pos for seq, pos in positions.items() if len(pos) >= 2}


def guess_key_length(ciphertext: str, max_length: int = 12) -> int:
    """The most likely key length between 2 and max_length.

    Careful: if the real length is 5, then 10 also divides all the distances.
    Return the shortest length that explains the text.
    """
    letters = [ord(c) - 65 for c in ciphertext.upper() if "A" <= c <= "Z"]
    upper = min(max_length, len(letters))
    if upper < 2:
        return min(2, max_length)

    best_length = 2
    best_score = float("-inf")
    for length in range(2, upper + 1):
        total_ll = 0.0
        for col in range(length):
            _, col_ll = _best_shift_and_score(letters[col::length])
            total_ll += col_ll
        # Penalize extra key parameters so multiples (e.g., 10 vs 5) lose
        penalized_score = total_ll - 1.8 * length
        if penalized_score > best_score:
            best_score = penalized_score
            best_length = length
    return best_length


def recover_key(ciphertext: str, key_length: int) -> str:
    """Given the key length, find the key by frequency analysis of each column."""
    if key_length < 1:
        raise ValueError("key_length must be at least 1.")
    letters = [ord(c) - 65 for c in ciphertext.upper() if "A" <= c <= "Z"]
    key_chars: list[str] = []
    for col in range(key_length):
        column = letters[col::key_length]
        if not column:
            key_chars.append("A")
        else:
            shift, _ = _best_shift_and_score(column)
            key_chars.append(chr(65 + shift))
    return "".join(key_chars)


def break_cipher(ciphertext: str) -> tuple[str, str]:
    """Full attack with no hints. Returns (key, plaintext)."""
    letters_count = sum(1 for c in ciphertext if c.isascii() and c.isalpha())
    max_len = min(20, max(12, letters_count // 20))
    key_length = guess_key_length(ciphertext, max_length=max_len)
    key = recover_key(ciphertext, key_length)
    plaintext = decrypt(ciphertext, key)
    return key, plaintext


if __name__ == "__main__":
    key, plaintext = break_cipher(load_ciphertext())
    print("key:", key)
    print(plaintext[:200])