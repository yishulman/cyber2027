"""
Homework 2 - student07
Substitution cipher and frequency analysis.

Run from anywhere:   python3 hw2.py
Output: the decrypted text, the full key, the experiment table,
        the Alice experiment, and the graph file hw2_graph.png
"""

import random
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # save the graph to a file, no window needed
import matplotlib.pyplot as plt

HERE = Path(__file__).parent

# English letters from most common to least common
ENGLISH_ORDER = "ETAOINSHRDLCUMWFGYPBVKJXQZ"

# English letter frequencies in percent
ENGLISH_FREQ = {
    "E": 12.7, "T": 9.1, "A": 8.2, "O": 7.5, "I": 7.0, "N": 6.7, "S": 6.3,
    "H": 6.1, "R": 6.0, "D": 4.3, "L": 4.0, "C": 2.8, "U": 2.8, "M": 2.4,
    "W": 2.4, "F": 2.2, "G": 2.0, "Y": 2.0, "P": 1.9, "B": 1.5, "V": 1.0,
    "K": 0.8, "J": 0.15, "X": 0.15, "Q": 0.1, "Z": 0.07,
}


# ---------------------------------------------------------------
# Reading the file
# ---------------------------------------------------------------
def read_cipher():
    lines = (HERE / "hw2.txt").read_text(encoding="utf-8").splitlines()
    # line 0 = title, line 1 = empty, line 2 = "substitution:", line 3 = the text
    return lines[3].strip()


# ---------------------------------------------------------------
# Counting
# ---------------------------------------------------------------
def count_letters(text):
    counts = {}
    for ch in text:
        if ch == " ":
            continue
        counts[ch] = counts.get(ch, 0) + 1
    return counts


def count_words(text):
    counts = {}
    for w in text.split():
        counts[w] = counts.get(w, 0) + 1
    return counts


def sort_by_count(counts):
    # most common first; on a tie, alphabetical order (so the result is always the same)
    return sorted(counts.items(), key=lambda pair: (-pair[1], pair[0]))


# ---------------------------------------------------------------
# Decryption
# ---------------------------------------------------------------
def decrypt(text, key):
    """key = dictionary {encrypted letter: real letter}. Unknown letters become '_'."""
    result = ""
    for ch in text:
        if ch == " ":
            result += " "
        else:
            result += key.get(ch, "_")
    return result


def encrypt(text, key):
    """key = dictionary {encrypted letter: real letter}, used in the other direction."""
    reverse = {plain: c for c, plain in key.items()}
    return "".join(reverse[ch] if ch != " " else " " for ch in text)


# ---------------------------------------------------------------
# Part 1: the key I found (encrypted letter -> real letter)
# Every decision is explained in answers.md, section 1.
# ---------------------------------------------------------------
KEY = {
    # step 1: frequency
    "J": "E",   # most common letter, 13.7%  (E in English: 12.7%)
    # step 2: the most common word
    "G": "T",   # GVJ = THE  (39 times)
    "V": "H",
    # step 3: one-letter word + THAT
    "N": "A",   # N alone 9 times, and GVNG = TH_T -> THAT
    # step 4: common short words
    "R": "O",   # GR = TO
    "U": "N",   # NUP = AND
    "P": "D",
    # step 5: reading words that are almost complete
    "T": "Y",   # NUTRUJ = AN_ONE -> ANYONE
    "Y": "F",   # RY = O_ -> OF   ("MOST OF THE WATER")
    "D": "W",   # DNGJO = _ATE_ -> WATER
    "O": "R",
    "H": "V",   # first word: _OLUNTEER_ -> VOLUNTEERS
    "E": "L",
    "W": "U",
    "A": "S",
    "M": "C",   # MEJNUJP = _LEANED -> CLEANED
    "K": "B",   # KJNMV = _EACH -> BEACH
    "Q": "P",   # QENAGBM = _LAST_C -> PLASTIC
    "B": "I",
    "X": "X",   # JXQJMGJP = E_PECTED -> EXPECTED (X maps to itself!)
    "F": "M",   # FROJ = _ORE -> MORE
    "L": "G",   # LRRP = _OOD -> GOOD
    "C": "K",   # POBUCBUL = DRIN_ING -> DRINKING
    "Z": "Q",   # AZWNOJ = S_UARE -> SQUARE   (only 2 times in the whole text)
    "I": "J",   # IWAG = _UST -> JUST         (only 1 time in the whole text)
    # Z never appears in the real text, so the cipher letter for Z is
    # whatever cipher letter is left over: S (it never appears in the cipher text).
    "S": "Z",
}


def check_key(key):
    assert len(key) == 26, "the key must have 26 letters"
    assert len(set(key.values())) == 26, "two cipher letters point to the same real letter"


# ---------------------------------------------------------------
# Part 2: the automatic breaker - frequency order only
# ---------------------------------------------------------------
def frequency_breaker(text):
    """Most common cipher letter -> E, second -> T, and so on."""
    ordered = sort_by_count(count_letters(text))
    guess = {}
    for i, (cipher_letter, n) in enumerate(ordered):
        guess[cipher_letter] = ENGLISH_ORDER[i]
    return guess


def score(guess, true_key):
    """How many letters did the breaker map correctly?"""
    correct = [c for c in guess if guess[c] == true_key[c]]
    return sorted(correct)


def run_experiment(cipher, lengths):
    rows = []
    for n in lengths:
        part = cipher[:n]
        guess = frequency_breaker(part)
        correct = score(guess, KEY)
        rows.append({
            "length": n,
            "present": len(guess),          # different letters that appear in this part
            "correct": len(correct),
            "correct_letters": correct,
            "readable": decrypt(part, guess)[:60],
        })
    return rows


def make_graph(rows, filename):
    lengths = [r["length"] for r in rows]
    correct = [r["correct"] for r in rows]
    present = [r["present"] for r in rows]

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(lengths, present, marker="s", linestyle="--", color="gray",
            label="Different letters that appear in the text")
    ax.plot(lengths, correct, marker="o", linewidth=2.5, color="#1f6fb4",
            label="Letters the breaker mapped correctly")
    for x, y in zip(lengths, correct):
        ax.annotate(str(y), (x, y), textcoords="offset points", xytext=(0, 8),
                    ha="center", fontsize=11, color="#1f6fb4")
    ax.set_xscale("log")
    ax.set_xticks(lengths)
    ax.set_xticklabels([str(n) for n in lengths])
    ax.set_ylim(0, 27)
    ax.set_xlabel("Length of the text (characters, log scale)")
    ax.set_ylabel("Number of letters (out of 26)")
    ax.set_title("Frequency-only breaker: how much text is needed? (student07)")
    ax.grid(True, alpha=0.3)
    ax.legend(loc="center right")
    fig.tight_layout()
    fig.savefig(filename, dpi=150)
    plt.close(fig)


# ---------------------------------------------------------------
# "Why" question 2: Alice adds random letters between the words
# ---------------------------------------------------------------
def add_random_letters(plain, per_gap, rng):
    """Between every two words, put `per_gap` random letters as extra 'words'."""
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    out = []
    for word in plain.split():
        out.append(word)
        for _ in range(per_gap):
            out.append(rng.choice(alphabet))
    return " ".join(out)


def alice_experiment(plain, levels, trials=50):
    results = []
    for per_gap in levels:
        scores = []
        removed_scores = []
        e_share = []
        e_first = 0
        for t in range(trials):
            rng = random.Random(t)
            noisy_plain = add_random_letters(plain, per_gap, rng)
            noisy_cipher = encrypt(noisy_plain, KEY)
            # Eve does not know the trick: frequency analysis on everything
            guess = frequency_breaker(noisy_cipher)
            scores.append(len(score(guess, KEY)))
            # how strong is E (cipher letter J) after adding the noise?
            c = count_letters(noisy_cipher)
            e_share.append(c["J"] / sum(c.values()) * 100)
            if guess["J"] == "E":
                e_first += 1
            # Eve knows the trick (Kerckhoffs): throw away the one-letter fillers
            tokens = noisy_cipher.split()
            real_only = " ".join(tokens[i] for i in range(0, len(tokens), per_gap + 1))
            removed_scores.append(len(score(frequency_breaker(real_only), KEY)))
        results.append((per_gap, sum(scores) / trials, sum(removed_scores) / trials,
                        sum(e_share) / trials, e_first / trials * 100))
    return results


# ---------------------------------------------------------------
# main
# ---------------------------------------------------------------
def main():
    cipher = read_cipher()
    check_key(KEY)
    plain = decrypt(cipher, KEY)

    print("=== Letter frequencies in the cipher text ===")
    counts = count_letters(cipher)
    total = sum(counts.values())
    for letter, n in sort_by_count(counts):
        print(f"{letter}  {n:4}  {n / total * 100:5.1f}%")
    print("Total letters:", total, "| letters that never appear:",
          [c for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ" if c not in counts])

    print("\n=== Most common cipher words ===")
    for w, n in sort_by_count(count_words(cipher))[:10]:
        print(f"{w:8} {n:3}   ->  {decrypt(w, KEY)}")

    print("\n=== Part 1: decrypted text ===")
    print(plain)

    print("\n=== Part 1: full key (real letter -> cipher letter) ===")
    reverse = {p: c for c, p in KEY.items()}
    print("real:   " + " ".join("ABCDEFGHIJKLMNOPQRSTUVWXYZ"))
    print("cipher: " + " ".join(reverse[p] for p in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"))

    print("\n=== Part 2: frequency-only breaker ===")
    lengths = [100, 250, 500, 1000, 2000]
    rows = run_experiment(cipher, lengths)
    print("length | letters present | correct | which ones")
    for r in rows:
        print(f"{r['length']:6} | {r['present']:15} | {r['correct']:7} | {' '.join(r['correct_letters'])}")
    for r in rows:
        print(f"{r['length']:5}: {r['readable']}")
    make_graph(rows, HERE / "hw2_graph.png")
    print("Graph saved to hw2_graph.png")

    print("\n=== Part 3: what the 2000-character breaker got wrong ===")
    part = cipher[:2000]
    part_counts = count_letters(part)
    guess = frequency_breaker(part)
    rank = {c: i + 1 for i, (c, n) in enumerate(sort_by_count(part_counts))}
    for c, p in sorted(KEY.items(), key=lambda kv: ENGLISH_ORDER.index(kv[1])):
        mark = "OK " if guess.get(c) == p else "BAD"
        g = guess.get(c, "-")
        print(f"{mark} real {p} ({ENGLISH_FREQ[p]:5.2f}% in English)  appears {part_counts.get(c, 0):3}x "
              f"rank {rank.get(c, '-')!s:>2}  -> breaker said {g}")

    print("\n=== Why question 2: Alice's random letters ===")
    print("(average of 50 runs with different random letters)")
    print("fillers per gap | correct (Eve doesn't know) | correct (Eve removes fillers) | E share | E still #1")
    for per_gap, avg, avg_removed, share, first in alice_experiment(plain, [0, 1, 2, 3, 5]):
        print(f"{per_gap:15} | {avg:26.1f} | {avg_removed:29.1f} | {share:6.1f}% | {first:9.0f}%")


if __name__ == "__main__":
    main()
