
"""Hanukkah challenge - solution and experiments."""

from pathlib import Path
from itertools import product
from collections import defaultdict
import heapq
import math
import time

ALPHABET = "אבגדהוזחטיכלמנסעפצקרשת"
FINALS = str.maketrans("ךםןףץ", "כמנפצ")
DREIDELS = {"ש": "נגהש", "פ": "נגהפ"}
SPINS = range(4, 9)

HERE = Path(__file__).resolve().parent
STORIES = HERE.parents[2] / "assignments" / "hw-hanukkah" / "stories.md"

N_ALPHA = len(ALPHABET)
CHAR_TO_IDX = {c: i for i, c in enumerate(ALPHABET)}
MODEL_CACHE = None


def normalize(text):
    return "".join(c for c in text.translate(FINALS) if c in ALPHABET)


def load_letter(path=None):
    path = Path(path) if path else HERE / "letter.txt"
    lines = path.read_text(encoding="utf-8").splitlines()
    return normalize("".join(
        line.strip() for line in lines
        if line.strip() and not line.strip().startswith("#")
    ))


def candidate_primers(dreidel_letters, spins):
    return ["".join(p) for p in product(dreidel_letters, repeat=spins)]


def unique_primers_for_spins(spins):
    primers = set()
    for letters in DREIDELS.values():
        primers.update(candidate_primers(letters, spins))
    return sorted(primers)


def encrypt(plaintext, primer):
    plaintext = normalize(plaintext)
    primer = normalize(primer)

    plain_indices = [CHAR_TO_IDX[c] for c in plaintext]
    primer_indices = [CHAR_TO_IDX[c] for c in primer]
    result = []

    for i, p in enumerate(plain_indices):
        key = (
            primer_indices[i]
            if i < len(primer_indices)
            else plain_indices[i - len(primer_indices)]
        )
        result.append(ALPHABET[(p + key) % N_ALPHA])

    return "".join(result)


def decrypt(ciphertext, primer):
    ciphertext = normalize(ciphertext)
    primer = normalize(primer)

    cipher_indices = [CHAR_TO_IDX[c] for c in ciphertext]
    primer_indices = [CHAR_TO_IDX[c] for c in primer]
    plain_indices = []

    for i, c in enumerate(cipher_indices):
        key = (
            primer_indices[i]
            if i < len(primer_indices)
            else plain_indices[i - len(primer_indices)]
        )
        plain_indices.append((c - key) % N_ALPHA)

    return "".join(ALPHABET[i] for i in plain_indices)


def build_model():
    if not STORIES.exists():
        raise FileNotFoundError(f"Corpus not found: {STORIES}")

    corpus = normalize(STORIES.read_text(encoding="utf-8"))

    if len(corpus) < 100:
        raise ValueError("stories.md is too short.")

    indices = [CHAR_TO_IDX[c] for c in corpus]
    n = len(indices)

    count1 = [0] * N_ALPHA
    count2 = [[0] * N_ALPHA for _ in range(N_ALPHA)]
    count3 = [
        [[0] * N_ALPHA for _ in range(N_ALPHA)]
        for _ in range(N_ALPHA)
    ]

    for i, current in enumerate(indices):
        count1[current] += 1

        if i >= 1:
            count2[indices[i - 1]][current] += 1

        if i >= 2:
            count3[indices[i - 2]][indices[i - 1]][current] += 1

    p1 = [(count1[a] + 1) / (n + N_ALPHA) for a in range(N_ALPHA)]
    log_p1 = [math.log(p) for p in p1]

    alpha2 = 5.0
    p2 = [[0.0] * N_ALPHA for _ in range(N_ALPHA)]
    log_p2 = [[0.0] * N_ALPHA for _ in range(N_ALPHA)]

    for a in range(N_ALPHA):
        total = sum(count2[a])
        for b in range(N_ALPHA):
            probability = (
                count2[a][b] + alpha2 * p1[b]
            ) / (total + alpha2)

            p2[a][b] = probability
            log_p2[a][b] = math.log(probability)

    alpha3 = 3.0
    log_p3 = [
        [[0.0] * N_ALPHA for _ in range(N_ALPHA)]
        for _ in range(N_ALPHA)
    ]

    for a in range(N_ALPHA):
        for b in range(N_ALPHA):
            total = sum(count3[a][b])

            for c in range(N_ALPHA):
                probability = (
                    count3[a][b][c] + alpha3 * p2[b][c]
                ) / (total + alpha3)

                log_p3[a][b][c] = math.log(probability)

    return log_p1, log_p2, log_p3


def get_model():
    global MODEL_CACHE

    if MODEL_CACHE is None:
        MODEL_CACHE = build_model()

    return MODEL_CACHE


def unigram_score(text):
    text = normalize(text)

    if not text:
        return float("-inf")

    log_p1, _, _ = get_model()

    return sum(log_p1[CHAR_TO_IDX[c]] for c in text) / len(text)


def bigram_score(text):
    text = normalize(text)

    if not text:
        return float("-inf")

    if len(text) == 1:
        return unigram_score(text)

    _, log_p2, _ = get_model()
    indices = [CHAR_TO_IDX[c] for c in text]

    total = sum(
        log_p2[indices[i - 1]][indices[i]]
        for i in range(1, len(indices))
    )

    return total / (len(indices) - 1)


def hebrew_score(text):
    text = normalize(text)

    if not text:
        return float("-inf")

    log_p1, log_p2, log_p3 = get_model()
    indices = [CHAR_TO_IDX[c] for c in text]
    n = len(indices)

    if n == 1:
        return log_p1[indices[0]]

    if n == 2:
        return bigram_score(text)

    total = log_p1[indices[0]] + 0.3 * log_p1[indices[1]]
    total += 0.7 * log_p2[indices[0]][indices[1]]

    for i in range(2, n):
        a, b, c = indices[i - 2:i + 1]

        total += (
            0.1 * log_p1[c]
            + 0.35 * log_p2[b][c]
            + 0.55 * log_p3[a][b][c]
        )

    return total / n


def fast_candidate_search(ciphertext, keep_per_dreidel=40):
    """Shortlist likely primers using the Autokey column structure."""
    log_p1, log_p2, _ = get_model()
    ct_indices = [CHAR_TO_IDX[c] for c in normalize(ciphertext)]
    n = len(ct_indices)

    if not n:
        raise ValueError("Ciphertext is empty.")

    possible_letters = sorted(set("".join(DREIDELS.values())))
    shortlist = []

    for spins in SPINS:
        columns = [{} for _ in range(spins)]
        unigram_totals = [{} for _ in range(spins)]

        for j in range(spins):
            for first_letter in possible_letters:
                key = CHAR_TO_IDX[first_letter]
                decrypted = []
                score = 0.0

                for pos in range(j, n, spins):
                    plain = (ct_indices[pos] - key) % N_ALPHA
                    decrypted.append(plain)
                    score += log_p1[plain]
                    key = plain

                columns[j][first_letter] = decrypted
                unigram_totals[j][first_letter] = score

        pair_totals = [{} for _ in range(spins)]

        for j in range(spins):
            next_j = (j + 1) % spins

            for first_letter in possible_letters:
                first_column = columns[j][first_letter]
                pair_totals[j][first_letter] = {}

                for second_letter in possible_letters:
                    second_column = columns[next_j][second_letter]

                    if j < spins - 1:
                        count = min(len(first_column), len(second_column))
                        score = sum(
                            log_p2[first_column[t]][second_column[t]]
                            for t in range(count)
                        )
                    else:
                        count = max(0, len(second_column) - 1)
                        score = sum(
                            log_p2[first_column[t]][second_column[t + 1]]
                            for t in range(count)
                        )

                    pair_totals[j][first_letter][second_letter] = score

        for dreidel_id, letters in DREIDELS.items():
            scored = []

            for primer in candidate_primers(letters, spins):
                score = 0.0

                for j in range(spins):
                    a = primer[j]
                    b = primer[(j + 1) % spins]

                    score += (
                        0.2 * unigram_totals[j][a]
                        + pair_totals[j][a][b]
                    )

                scored.append((score, dreidel_id, primer))

            shortlist.extend(
                heapq.nlargest(
                    keep_per_dreidel,
                    scored,
                    key=lambda item: item[0]
                )
            )

    return shortlist


def break_letter(ciphertext):
    shortlist = fast_candidate_search(ciphertext)

    best_score = float("-inf")
    best_result = None

    for _, dreidel, primer in shortlist:
        plaintext = decrypt(ciphertext, primer)
        score = hebrew_score(plaintext)

        if score > best_score:
            best_score = score
            best_result = (dreidel, primer, plaintext)

    return best_result


# --------------------------------------------------
# Experiment 1: unique primers and runtime
# --------------------------------------------------

def experiment_1_timings(ciphertext):
    spin_counts = []
    runtimes = []

    for spins in SPINS:
        primers = unique_primers_for_spins(spins)

        start = time.perf_counter()

        for primer in primers:
            plaintext = decrypt(ciphertext, primer)
            bigram_score(plaintext)

        elapsed = time.perf_counter() - start

        spin_counts.append(spins)
        runtimes.append(elapsed)

        print(
            f"{spins} spins: {len(primers):,} unique primers, "
            f"{elapsed:.2f} seconds"
        )

    print(
        "Total unique primers:",
        sum(len(unique_primers_for_spins(s)) for s in SPINS)
    )

    try:
        import matplotlib.pyplot as plt

        plt.figure(figsize=(7, 4))
        plt.plot(spin_counts, runtimes, marker="o")
        plt.title("Runtime vs. number of spins")
        plt.xlabel("Number of spins")
        plt.ylabel("Runtime (seconds)")
        plt.xticks(list(SPINS))
        plt.grid(True)
        plt.tight_layout()
        plt.savefig(HERE / "timings.png")
        print("Graph saved as timings.png")
        plt.show()

    except ImportError:
        print("Install matplotlib with: py -m pip install matplotlib")


# --------------------------------------------------
# Experiment 2: unigram and bigram rankings
# --------------------------------------------------

def experiment_2_ranking(ciphertext, true_primer):
    all_primers = []

    for spins in SPINS:
        all_primers.extend(unique_primers_for_spins(spins))

    for label, length in [
        ("30", 30),
        ("60", 60),
        ("full", len(ciphertext))
    ]:
        unigram_results = []
        bigram_results = []

        prefix = ciphertext[:length]

        for primer in all_primers:
            plaintext = decrypt(prefix, primer)

            unigram_results.append(
                (unigram_score(plaintext), primer)
            )

            bigram_results.append(
                (bigram_score(plaintext), primer)
            )

        unigram_results.sort(reverse=True)
        bigram_results.sort(reverse=True)

        unigram_rank = next(
            i for i, (_, p) in enumerate(unigram_results, 1)
            if p == true_primer
        )

        bigram_rank = next(
            i for i, (_, p) in enumerate(bigram_results, 1)
            if p == true_primer
        )

        print(
            f"{label} letters: "
            f"unigram rank={unigram_rank:,}, "
            f"bigram rank={bigram_rank:,}"
        )


# --------------------------------------------------
# Experiment 3: Kasiski
# --------------------------------------------------

def experiment_3_kasiski(ciphertext, min_length=3, max_length=5):
    print("\n--- Kasiski examination ---")
    all_distances = []

    for size in range(min_length, max_length + 1):
        positions = defaultdict(list)

        for i in range(len(ciphertext) - size + 1):
            substring = ciphertext[i:i + size]
            positions[substring].append(i)

        repeated = {
            substring: locations
            for substring, locations in positions.items()
            if len(locations) >= 2
        }

        print(f"Length {size}: {len(repeated)} repeated sequences")

        for substring, locations in list(repeated.items())[:10]:
            distances = [
                locations[i + 1] - locations[i]
                for i in range(len(locations) - 1)
            ]

            all_distances.extend(distances)

            print(
                f"  {substring}: positions={locations}, "
                f"distances={distances}"
            )

    if all_distances:
        common_divisor = all_distances[0]

        for distance in all_distances[1:]:
            common_divisor = math.gcd(common_divisor, distance)

        print("Distances:", all_distances)
        print("GCD:", common_divisor)
    else:
        print("No repeated sequences found.")


# --------------------------------------------------
# Main
# --------------------------------------------------

if __name__ == "__main__":
    ciphertext = load_letter()

    dreidel, primer, plaintext = break_letter(ciphertext)

    print(
        f"Likely solution: dreidel={dreidel}, "
        f"spins={len(primer)}, primer={primer}"
    )
    print("Decrypted text:")
    print(plaintext)

    print("Starting Experiment 1")
    experiment_1_timings(ciphertext)

    print("Starting Experiment 2")
    experiment_2_ranking(ciphertext, "גנגנהפנ")

    print("Starting Experiment 3")
    experiment_3_kasiski(ciphertext)