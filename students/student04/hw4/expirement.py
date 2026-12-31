import math
import os
import sys
from collections import Counter
from pathlib import Path
import matplotlib.pyplot as plt


def load_long_text() -> bytes:
    # אם הועבר נתיב לקובץ בשורת הפקודה - נשתמש בו
    if len(sys.argv) > 1:
        return Path(sys.argv[1]).read_bytes()

    # אחרת, ניקח טקסט ארוך באנגלית שקיים בכל התקנת פייתון (קבצי הספרייה התקנית)
    stdlib_dir = Path(os.__file__).resolve().parent
    chunks = []
    total = 0
    for p in sorted(stdlib_dir.glob("*.py")):
        raw = p.read_bytes()
        chunks.append(raw)
        total += len(raw)
        if total >= 150_000:  # ~150KB מספיק להיסטוגרמה חלקה מאוד
            break
    return b"".join(chunks)


def otp_encrypt(plaintext: bytes) -> tuple[bytes, bytes]:
    key = os.urandom(len(plaintext))
    n = len(plaintext)
    ct_int = int.from_bytes(plaintext, "big") ^ int.from_bytes(key, "big")
    ciphertext = ct_int.to_bytes(n, "big")
    return ciphertext, key


def byte_entropy(data: bytes) -> float:
    n = len(data)
    counts = Counter(data)
    return -sum((c / n) * math.log2(c / n) for c in counts.values())


def main():
    data = load_long_text()
    ciphertext, _ = otp_encrypt(data)

    expected = len(data) / 256
    pt_counts = Counter(data)
    ct_counts = [ciphertext.count(i) for i in range(256)]
    print(f"אורך הטקסט: {len(data):,} בתים (ממוצע צפוי לכל ערך בהתפלגות אחידה: {expected:.1f})")
    print(f"לפני ההצפנה: {len(pt_counts)} ערכי בייטים שונים, מקסימום שכיחות = {max(pt_counts.values()):,}, אנטרופיה = {byte_entropy(data):.3f} ביט/בית")
    print(f"אחרי ההצפנה: {sum(c > 0 for c in ct_counts)} ערכי בייטים שונים, טווח שכיחויות = [{min(ct_counts)}, {max(ct_counts)}], אנטרופיה = {byte_entropy(ciphertext):.3f} ביט/בית")

    fig, axes = plt.subplots(1, 2, figsize=(13, 4.5))

    axes[0].hist(list(data), bins=range(257), color="steelblue", edgecolor="none")
    axes[0].set_title("Before OTP Encryption (Plaintext Bytes)")
    axes[0].set_xlabel("Byte value (0–255)")
    axes[0].set_ylabel("Frequency")
    axes[0].set_xlim(0, 255)

    axes[1].hist(list(ciphertext), bins=range(257), color="darkorange", edgecolor="none")
    axes[1].axhline(expected, color="red", linestyle="--", linewidth=1.2, label=f"Expected uniform ({expected:.1f})")
    axes[1].set_title("After OTP Encryption (Ciphertext Bytes)")
    axes[1].set_xlabel("Byte value (0–255)")
    axes[1].set_ylabel("Frequency")
    axes[1].set_xlim(0, 255)
    axes[1].legend()

    plt.tight_layout()
    plt.savefig("otp_histogram.png", dpi=150)
    plt.show()


if __name__ == "__main__":
    main()