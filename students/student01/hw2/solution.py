"""Homework 2 - substitution-cipher decryption for student01."""
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
ENGLISH_FREQUENCY = "ETAOINSHRDLCUMWFGYPBVKJXQZ"

# Full mapping from ciphertext letter to plaintext letter.
SUBSTITUTION = dict(zip(
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
    "WIBQFUXMSGTPCORZEDLVHJNKAY",
))


def load_ciphertext(path=None) -> str:
    path = Path(path) if path else HERE / "hw2.txt"
    lines = [line.strip() for line in path.read_text(encoding="utf-8").splitlines()]
    return "".join(line for line in lines if line and not line.startswith("#"))


def frequency_mapping(ciphertext: str) -> dict[str, str]:
    rank = [letter for letter, _ in Counter(ciphertext).most_common()]
    mapping = {letter: ENGLISH_FREQUENCY[i] for i, letter in enumerate(rank)}
    return mapping


def decrypt(ciphertext: str, mapping=None) -> str:
    mapping = SUBSTITUTION if mapping is None else mapping
    return "".join(mapping.get(letter, letter) for letter in ciphertext)


if __name__ == "__main__":
    ciphertext = load_ciphertext()
    print(decrypt(ciphertext))
