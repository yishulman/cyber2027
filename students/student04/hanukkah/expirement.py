import math
import time
from collections import defaultdict
import matplotlib.pyplot as plt

from solution import (
    ALPHABET,
    DREIDELS,
    SPINS,
    _CHAR_TO_IDX,
    _N_ALPHA,
    _get_model,
    break_letter,
    candidate_primers,
    decrypt,
    load_letter,
)


def unique_primers_for_spins(spins: int) -> list[str]:
    seen = set()
    for letters in DREIDELS.values():
        seen.update(candidate_primers(letters, spins))
    return sorted(seen)


def score_1_letter(text: str) -> float:
    """Pure 1-letter (unigram) Hebrew score."""
    log_p1, _, _ = _get_model()
    return sum(log_p1[_CHAR_TO_IDX[c]] for c in text) / len(text)


def score_2_letters(text: str) -> float:
    """Pure 2-letter (bigram) Hebrew score."""
    _, log_p2, _ = _get_model()
    if len(text) < 2:
        return score_1_letter(text)
    idx = [_CHAR_TO_IDX[c] for c in text]
    return sum(log_p2[idx[i - 1]][idx[i]] for i in range(1, len(idx))) / (len(idx) - 1)


def experiment_1_timings(ct: str):
    times = []
    counts = []
    for s in SPINS:
        primers = unique_primers_for_spins(s)
        counts.append(len(primers))
        t0 = time.perf_counter()
        best_score = float("-inf")
        for pr in primers:
            pt = decrypt(ct, pr)
            sc = score_2_letters(pt)
            if sc > best_score:
                best_score = sc
        dt = time.perf_counter() - t0
        times.append(dt)
        print(f"spins={s}: {len(primers):6d} unique primers, time={dt:.4f}s")

    print(f"Total unique primers: {sum(counts)}")

    plt.figure(figsize=(7, 4))
    plt.plot(list(SPINS), times, marker="o")
    plt.title("Brute-force time vs. number of spins")
    plt.xlabel("Spins")
    plt.ylabel("Time (seconds)")
    plt.grid(True)
    plt.tight_layout()
    plt.savefig("timings.png")
    plt.show()


def experiment_2_ranking(ct: str, true_primer: str):
    all_primers = []
    for s in SPINS:
        all_primers.extend(unique_primers_for_spins(s))

    for length_label, prefix in [("full", ct), ("60", ct[:60]), ("30", ct[:30])]:
        scores_1 = []
        scores_2 = []
        for pr in all_primers:
            pt = decrypt(prefix, pr)
            scores_1.append((score_1_letter(pt), pr))
            scores_2.append((score_2_letters(pt), pr))

        scores_1.sort(reverse=True)
        scores_2.sort(reverse=True)

        rank_1 = next(i + 1 for i, (_, pr) in enumerate(scores_1) if pr == true_primer)
        rank_2 = next(i + 1 for i, (_, pr) in enumerate(scores_2) if pr == true_primer)
        print(
            f"Length {length_label:>4s} ({len(prefix):3d} chars): "
            f"1-letter rank = {rank_1:6d} (top1={scores_1[0][1]}), "
            f"2-letter rank = {rank_2:6d} (top1={scores_2[0][1]})"
        )


def experiment_3_kasiski(ct: str, min_len: int = 3, max_len: int = 5):
    print("\n--- Kasiski Examination ---")
    all_distances = []
    for k in range(min_len, max_len + 1):
        positions = defaultdict(list)
        for i in range(len(ct) - k + 1):
            positions[ct[i : i + k]].append(i)
        repeats = {sub: pos for sub, pos in positions.items() if len(pos) >= 2}
        if repeats:
            print(f"Length {k}: {len(repeats)} repeated substrings")
            for sub, pos in list(repeats.items())[:10]:
                dists = [pos[j + 1] - pos[j] for j in range(len(pos) - 1)]
                all_distances.extend(dists)
                print(f"  {sub}: positions={pos}, distances={dists}")
        else:
            print(f"Length {k}: no repeats")

    if all_distances:
        g = all_distances[0]
        for d in all_distances[1:]:
            g = math.gcd(g, d)
        print("All distances:", all_distances)
        print("GCD of all distances:", g)


if __name__ == "__main__":
    ct = load_letter()
    dreidel, true_primer, pt = break_letter(ct)
    print(f"Found solution: dreidel={dreidel}, spins={len(true_primer)}, primer={true_primer}\n")

    experiment_1_timings(ct)
    print()
    experiment_2_ranking(ct, true_primer)
    experiment_3_kasiski(ct)