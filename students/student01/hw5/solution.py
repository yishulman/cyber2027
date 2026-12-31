"""Homework 5 - Eve's case file."""
import hashlib
import sys
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
for folder in HERE.parents:
    if (folder / "assignments" / "hw5" / "tools.py").exists():
        sys.path.insert(0, str(folder / "assignments" / "hw5"))
        break
import tools


M = 1_000_000_000
TYPES = ("transposition", "substitution", "vigenere", "lcg", "otp")
AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

FINDINGS = {
    "types": {"A": "substitution", "B": "transposition", "C": "otp", "D": "vigenere", "E": "lcg"},
    "multiply": 0,
    "add": 0,
    "crib": "",
}


def load_hw5(path=None) -> dict:
    path = Path(path) if path else HERE / "hw5.txt"
    messages, name = {}, None
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line.startswith("[") and line.endswith("]"):
            name = line[1:-1]
            messages[name] = ""
        elif name and line and not line.startswith("#"):
            messages[name] += line + (" " if " " in line else "")
    return {k: bytes.fromhex(v) if " " in v else v for k, v in messages.items()}


def next_number(x: int, multiply: int, add: int) -> int:
    return (multiply * x + add) % M


def previous_number(x: int, multiply: int, add: int) -> int:
    return (x - add) * pow(multiply, -1, M) % M


def _ic(text: str) -> float:
    counts = Counter(text)
    n = sum(counts.values())
    if n < 2:
        return 0.0
    return sum(v * (v - 1) for v in counts.values()) / (n * (n - 1))


def diagnose(message) -> str:
    if isinstance(message, str):
        text = "".join(c for c in message.upper() if c in AZ)
        ic = _ic(text)
        if ic < 0.055:
            return "vigenere"
        subst = tools.break_substitution(text)
        subst_score = tools.english_score(subst)
        vig_score = tools.english_score(tools.break_vigenere(text)[1])
        if subst_score > -6.0 and subst_score > vig_score + 1.0:
            return "substitution"
        return "transposition"

    # Four-byte LCG states expose the strongest bias in the first byte of each
    # aligned block. A real OTP has no such block boundary.
    block_first = message[0::4]
    counts = Counter(block_first)
    n = len(block_first)
    if not n:
        return "otp"
    chi = sum((counts[i] - n / 256) ** 2 / (n / 256) for i in range(256))
    return "lcg" if chi > 400 else "otp"


def crack_lcg(ciphertext: bytes, crib: bytes, multiply: int, add: int):
    if not crib:
        return None
    if len(crib) < 4:
        return None
    for block_pos in range(0, len(ciphertext) - 3, 4):
        if len(crib) < 4:
            continue
        block_in_crib = block_pos
        for crib_pos in range(0, len(crib) - 3):
            absolute = block_in_crib - crib_pos
            if absolute < 0 or absolute + len(crib) > len(ciphertext):
                continue
            candidate = int.from_bytes(
                bytes(ciphertext[block_pos + i] ^ crib[crib_pos + i] for i in range(4)),
                "big",
            )
            number = candidate
            for _ in range(block_pos // 4):
                number = previous_number(number, multiply, add)
            out = bytearray()
            seed_number = number
            while len(out) < len(ciphertext):
                out.extend(seed_number.to_bytes(4, "big"))
                seed_number = next_number(seed_number, multiply, add)
            stream = bytes(out[:len(ciphertext)])
            plain = bytes(c ^ s for c, s in zip(ciphertext, stream))
            if crib in plain:
                return plain
    return None


def two_keys(ciphertext: bytes):
    positive = ("SAVETHEPLANPROTECTTHECIVILIANSANDENDTHECONFLICT")
    negative = ("KILLTHEPLANHARMTHECIVILIANSANDCONTINUETHEWAR")
    positive = (positive + "X" * 40)[:40].encode("ascii")
    negative = (negative + "Y" * 40)[:40].encode("ascii")
    return (
        bytes(c ^ p for c, p in zip(ciphertext[:40], positive)),
        bytes(c ^ n for c, n in zip(ciphertext[:40], negative)),
    )


def characterize(prg) -> dict:
    seed = bytes(range(16))
    stream = prg(seed, 65536)
    ones = 100 * sum(value.bit_count() for value in stream) / (len(stream) * 8)
    counts = Counter(stream)
    histogram = sum((counts[i] - 256) ** 2 / 256 for i in range(256))
    seen = set()
    repeats = 0
    for i in range(0, len(stream), 8):
        block = stream[i:i + 8]
        if block in seen:
            repeats += 1
        seen.add(block)
    base = prg(seed, 64)
    changed = 0
    comparisons = 0
    for bit_index in range(128):
        flipped = bytearray(seed)
        flipped[bit_index // 8] ^= 1 << (7 - bit_index % 8)
        altered = prg(bytes(flipped), 64)
        for old, new in zip(base, altered):
            changed += (old ^ new).bit_count()
            comparisons += 8
    avalanche = 100 * changed / comparisons
    return {
        "ones": round(ones, 2),
        "histogram": round(histogram, 2),
        "repeats": repeats,
        "avalanche": round(avalanche, 2),
    }


def prg_v1(seed: bytes, n: int) -> bytes:
    bits = [
        (seed[i // 8] >> (7 - i % 8)) & 1
        for i in range(128)
    ]
    if not any(bits):
        bits[-1] = 1
    # Generate a packed byte stream directly from the 128-bit LFSR.
    out = bytearray()
    while len(out) < n:
        value = 0
        for bit_number in range(8):
            value = (value << 1) | bits[0]
            new = bits[0] ^ bits[1] ^ bits[2] ^ bits[7]
            bits = bits[1:] + [new]
        out.append(value)
    return bytes(out)


def predict_v1(seen: bytes, n: int) -> bytes:
    bits = []
    for value in seen[:128 // 8]:
        for shift in range(7, -1, -1):
            bits.append((value >> shift) & 1)
    if len(bits) < 128:
        raise ValueError("need at least 128 seen bits")
    # The first 128 output bits are the initial state. Advance this state
    # to exactly the position of the seen stream, then return the suffix.
    output_bits = len(seen) * 8
    for _ in range(output_bits):
        new = bits[0] ^ bits[1] ^ bits[2] ^ bits[7]
        bits = bits[1:] + [new]
    out = bytearray()
    while len(out) < n:
        value = 0
        for _ in range(8):
            value = (value << 1) | bits[0]
            new = bits[0] ^ bits[1] ^ bits[2] ^ bits[7]
            bits = bits[1:] + [new]
        out.append(value)
    return bytes(out)


def prg_v2(seed: bytes, n: int) -> bytes:
    out = bytearray()
    counter = 0
    while len(out) < n:
        out.extend(hashlib.sha256(seed + counter.to_bytes(8, "big")).digest())
        counter += 1
    return bytes(out[:n])


if __name__ == "__main__":
    for letter, message in load_hw5().items():
        print(letter, "letters" if isinstance(message, str) else "bytes", len(message))
