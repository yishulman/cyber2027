"""Part B - Vigenere Key Length Experiment.

Place this file next to solution.py and hw3.txt, then run:
    python experiment.py
"""
from pathlib import Path
import random
import string

import matplotlib.pyplot as plt

from solution import break_cipher, encrypt, find_repeats, load_ciphertext


def random_key(length: int, rng: random.Random) -> str:
    return "".join(rng.choices(string.ascii_uppercase, k=length))


def run_experiment(seed: int = 42) -> None:
    rng = random.Random(seed)

    # 1. Recover the original plaintext from hw3.txt
    orig_key, plaintext = break_cipher(load_ciphertext())
    msg_len = len(plaintext)
    print(f"Decrypted hw3.txt (key={orig_key!r}, length={msg_len} letters)\n")

    # 2. Test random keys of lengths 5, 20, 100, and full message length
    key_lengths = [5, 20, 100, msg_len]
    labels = ["5", "20", "100", f"Full\n({msg_len})"]

    repeat_counts: list[int] = []
    total_occurrences: list[int] = []
    successes: list[bool] = []

    print(f"{'Key Length':<12} | {'Distinct 3-Repeats':<18} | {'Total Occurrences':<17} | {'break_cipher'}")
    print("-" * 68)

    for length in key_lengths:
        key = random_key(length, rng)
        ciphertext = encrypt(plaintext, key)

        repeats = find_repeats(ciphertext, length=3)
        distinct_repeats = len(repeats)
        occ_count = sum(len(pos) for pos in repeats.values())

        recovered_key, recovered_plaintext = break_cipher(ciphertext)
        ok = recovered_plaintext == plaintext

        repeat_counts.append(distinct_repeats)
        total_occurrences.append(occ_count)
        successes.append(ok)

        status = "SUCCESS" if ok else "FAIL"
        print(f"{length:<12} | {distinct_repeats:<18} | {occ_count:<17} | {status} (guessed len={len(recovered_key)})")

    # 3. Plot the results to a .png file
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.8))
    x = range(len(key_lengths))
    colors = ["#2e8b57" if ok else "#c0392b" for ok in successes]

    # Left plot: repeated 3-letter sequences
    bars = ax1.bar(x, repeat_counts, color=colors, edgecolor="black", alpha=0.85)
    ax1.set_xticks(list(x))
    ax1.set_xticklabels(labels)
    ax1.set_xlabel("Random Key Length")
    ax1.set_ylabel("Repeated 3-Letter Sequences (count)")
    ax1.set_title("Repeated 3-Grams vs. Key Length")
    ax1.grid(axis="y", linestyle="--", alpha=0.4)

    for bar, count in zip(bars, repeat_counts):
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + max(repeat_counts) * 0.02,
            str(count),
            ha="center",
            va="bottom",
            fontsize=10,
            fontweight="bold",
        )

    # Right plot: break_cipher success/failure
    y_vals = [1 if ok else 0 for ok in successes]
    bars2 = ax2.bar(x, y_vals, color=colors, edgecolor="black", alpha=0.85, width=0.5)
    ax2.set_xticks(list(x))
    ax2.set_xticklabels(labels)
    ax2.set_yticks([0, 1])
    ax2.set_yticklabels(["Fail (0)", "Success (1)"])
    ax2.set_ylim(0, 1.25)
    ax2.set_xlabel("Random Key Length")
    ax2.set_title("break_cipher() Outcome")
    ax2.grid(axis="y", linestyle="--", alpha=0.4)

    for bar, ok in zip(bars2, successes):
        ax2.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.04,
            "PASS" if ok else "FAIL",
            ha="center",
            va="bottom",
            fontsize=10,
            fontweight="bold",
        )

    fig.suptitle(f"Vigenere Security Experiment (Plaintext Length = {msg_len})", fontsize=13, fontweight="bold")
    plt.tight_layout()

    out_path = Path(__file__).with_name("experiment.png")
    plt.savefig(out_path, dpi=150, bbox_inches="tight")
    print(f"\nSaved plot to: {out_path}")


if __name__ == "__main__":
    run_experiment()