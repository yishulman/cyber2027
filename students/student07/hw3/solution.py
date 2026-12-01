"""Homework 3 - Vigenere and Kasiski.   student07

Run the attack on my text:     python3 solution.py
Run the experiment + graph:    python3 solution.py experiment
Run the tests (from the repo root):  pytest tests/hw3 --student student07

All texts are uppercase A-Z only, with no spaces.
"""
import random
import string
import sys
from pathlib import Path

ABC = string.ascii_uppercase

# How common each letter is in English (fractions that add up to about 1)
ENGLISH_FREQ = {
    "A": 0.082, "B": 0.015, "C": 0.028, "D": 0.043, "E": 0.127, "F": 0.022,
    "G": 0.020, "H": 0.061, "I": 0.070, "J": 0.0015, "K": 0.0077, "L": 0.040,
    "M": 0.024, "N": 0.067, "O": 0.075, "P": 0.019, "Q": 0.00095, "R": 0.060,
    "S": 0.063, "T": 0.091, "U": 0.028, "V": 0.0098, "W": 0.024, "X": 0.0015,
    "Y": 0.020, "Z": 0.00074,
}

# Index of coincidence: the chance that two random letters from a text are the same.
#   English text  -> about 0.066  (some letters are much more common than others)
#   random letters -> about 0.038  (1/26, every letter equally common)
ENGLISH_IC = 0.066
RANDOM_IC = 1 / 26


def load_ciphertext(path=None):
    """Read hw3.txt and return the ciphertext as one string of letters. (Ready - do not change.)"""
    path = Path(path) if path else Path(__file__).with_name("hw3.txt")
    lines = [l.strip() for l in path.read_text(encoding="utf-8").splitlines()]
    return "".join(l for l in lines if l and not l.startswith("#"))


# ---------------------------------------------------------------
# Level 1: the cipher itself
# ---------------------------------------------------------------
def shift_letter(letter, amount):
    """Move a letter `amount` places forward in the alphabet, wrapping Z -> A."""
    return ABC[(ABC.index(letter) + amount) % 26]


def encrypt(plaintext: str, key: str) -> str:
    """Vigenere encryption.  encrypt("ATTACKATDAWN", "LEMON") == "LXFOPVEFRNHR"

    Letter number i is shifted by key letter number i % len(key).
    Key letter A = shift 0, B = shift 1, ... Z = shift 25.
    """
    result = []
    for i, letter in enumerate(plaintext):
        key_letter = key[i % len(key)]
        result.append(shift_letter(letter, ABC.index(key_letter)))
    return "".join(result)


def decrypt(ciphertext: str, key: str) -> str:
    """The inverse of encrypt: shift every letter backwards instead of forwards."""
    result = []
    for i, letter in enumerate(ciphertext):
        key_letter = key[i % len(key)]
        result.append(shift_letter(letter, -ABC.index(key_letter)))
    return "".join(result)


# ---------------------------------------------------------------
# Level 2: Kasiski - finding the key length
# ---------------------------------------------------------------
def find_repeats(ciphertext: str, length: int = 3) -> dict[str, list[int]]:
    """Every sequence of `length` letters that appears at least twice.

    Returns {sequence: [all start positions, ascending, counted from 0]}.
    """
    positions = {}
    for start in range(len(ciphertext) - length + 1):
        seq = ciphertext[start:start + length]
        positions.setdefault(seq, []).append(start)   # starts are visited in order -> ascending
    return {seq: pos for seq, pos in positions.items() if len(pos) >= 2}


def repeat_distances(ciphertext: str, length: int = 3) -> list[int]:
    """Kasiski: the distance between every two neighbouring appearances of a repeated sequence."""
    distances = []
    for pos in find_repeats(ciphertext, length).values():
        for a, b in zip(pos, pos[1:]):
            distances.append(b - a)
    return distances


def kasiski_votes(ciphertext: str, max_length: int = 12, length: int = 3) -> dict[int, int]:
    """For every possible key length L: how many repeat distances are divisible by L."""
    distances = repeat_distances(ciphertext, length)
    return {L: sum(1 for d in distances if d % L == 0) for L in range(2, max_length + 1)}


def index_of_coincidence(text: str) -> float:
    """Chance that two letters picked at random from `text` are the same letter."""
    n = len(text)
    if n < 2:
        return 0.0
    counts = [text.count(c) for c in ABC]
    return sum(k * (k - 1) for k in counts) / (n * (n - 1))


def columns(ciphertext: str, key_length: int) -> list[str]:
    """Split the text into key_length columns: column j = letters j, j+L, j+2L, ...
    Every letter in one column was encrypted with the SAME key letter (a Caesar shift)."""
    return [ciphertext[j::key_length] for j in range(key_length)]


def average_column_ic(ciphertext: str, key_length: int) -> float:
    cols = columns(ciphertext, key_length)
    return sum(index_of_coincidence(c) for c in cols) / len(cols)


def guess_key_length(ciphertext: str, max_length: int = 12) -> int:
    """The most likely key length between 2 and max_length.

    Kasiski tells us WHICH lengths are possible (repeat distances are multiples of the
    key length). To decide between them we check each length L directly: if L is right,
    every column is a plain Caesar shift of English, so each column "looks like English"
    (index of coincidence near 0.066). If L is wrong, the columns are a mix of shifts and
    look random (near 0.038).

    The trap: if the real length is 5, then 10 also works (its columns are Caesar too).
    So we return the SHORTEST length whose columns look almost as English as the best one.
    """
    scores = {L: average_column_ic(ciphertext, L) for L in range(2, max_length + 1)}
    best = max(scores.values())
    # "good enough" = most of the way from random (0.038) up to the best score we saw
    threshold = RANDOM_IC + 0.75 * (best - RANDOM_IC)
    for L in range(2, max_length + 1):
        if scores[L] >= threshold:
            return L
    return max(scores, key=scores.get)


# ---------------------------------------------------------------
# Level 3: recovering the key
# ---------------------------------------------------------------
def chi_squared(text: str) -> float:
    """How far `text` is from normal English letter frequencies. Smaller = more English."""
    n = len(text)
    total = 0.0
    for c in ABC:
        expected = ENGLISH_FREQ[c] * n
        observed = text.count(c)
        total += (observed - expected) ** 2 / expected
    return total


def best_shift(column: str) -> int:
    """Try all 26 Caesar shifts of one column and keep the one that looks most like English.

    We compare the WHOLE column with the English table (chi-squared), not only
    "the most common letter is E" - that rule fails when a column happens to have
    more T or A than E.
    """
    best, best_score = 0, float("inf")
    for shift in range(26):
        candidate = "".join(shift_letter(c, -shift) for c in column)
        score = chi_squared(candidate)
        if score < best_score:
            best, best_score = shift, score
    return best


def recover_key(ciphertext: str, key_length: int) -> str:
    """Given the key length, find the key by frequency analysis of each column."""
    return "".join(ABC[best_shift(col)] for col in columns(ciphertext, key_length))


def break_cipher(ciphertext: str) -> tuple[str, str]:
    """Full attack with no hints. Returns (key, plaintext)."""
    key_length = guess_key_length(ciphertext)
    key = recover_key(ciphertext, key_length)
    return key, decrypt(ciphertext, key)


# ---------------------------------------------------------------
# Part B: the experiment - what happens when the key gets longer?
# ---------------------------------------------------------------
def random_key(rng, length):
    return "".join(rng.choice(ABC) for _ in range(length))


def run_experiment(trials=20):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    _, message = break_cipher(load_ciphertext())
    n = len(message)
    key_lengths = [5, 20, 100, n]
    labels = ["5", "20", "100", f"{n}\n(whole message)"]

    print(f"message length: {n} letters, {trials} random keys per length")
    print("key length | repeated 3-letter sequences (avg) | break_cipher succeeded")
    repeats_avg, success_pct = [], []
    for L in key_lengths:
        rng = random.Random(L)
        repeat_counts, wins = [], 0
        for _ in range(trials):
            key = random_key(rng, L)
            ct = encrypt(message, key)
            repeat_counts.append(len(find_repeats(ct, 3)))
            found_key, found_plain = break_cipher(ct)
            wins += found_plain == message
        repeats_avg.append(sum(repeat_counts) / trials)
        success_pct.append(wins / trials * 100)
        print(f"{L:10} | {repeats_avg[-1]:33.1f} | {wins}/{trials}")

    # For comparison: a text of random letters (no English at all) of the same length
    rng = random.Random(0)
    random_text_repeats = sum(
        len(find_repeats("".join(rng.choice(ABC) for _ in range(n)), 3)) for _ in range(trials)
    ) / trials
    print(f"random letters (no message at all): {random_text_repeats:.1f} repeated 3-letter sequences")

    fig, ax1 = plt.subplots(figsize=(8, 5))
    x = range(len(key_lengths))
    bars = ax1.bar(x, repeats_avg, color="#1f6fb4", width=0.55,
                   label="Repeated 3-letter sequences in the ciphertext")
    ax1.axhline(random_text_repeats, color="gray", linestyle="--",
                label=f"Same length of random letters ({random_text_repeats:.0f})")
    for b, v in zip(bars, repeats_avg):
        ax1.text(b.get_x() + b.get_width() / 2, v + 2, f"{v:.0f}", ha="center", color="#1f6fb4")
    ax1.set_xticks(list(x))
    ax1.set_xticklabels(labels)
    ax1.set_xlabel("Key length")
    ax1.set_ylabel("Repeated 3-letter sequences")

    ax2 = ax1.twinx()
    ax2.plot(list(x), success_pct, color="#d62728", marker="o", linewidth=2.5,
             label="break_cipher succeeded (%)")
    ax2.set_ylim(-5, 110)
    ax2.set_ylabel("break_cipher success (%)", color="#d62728")

    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, loc="upper right", fontsize=9)
    ax1.set_title(f"Longer key -> fewer repeats -> Kasiski fails  (student07, {trials} keys each)")
    fig.tight_layout()
    out = Path(__file__).with_name("experiment.png")
    fig.savefig(out, dpi=150)
    print("graph saved to", out.name)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "experiment":
        run_experiment()
    else:
        ct = load_ciphertext()
        key, plaintext = break_cipher(ct)
        print("key:", key)
        print(plaintext[:200])
