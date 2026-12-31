"""Hanukkah challenge - the entangled dreidels."""
from pathlib import Path
from itertools import product
from collections import Counter


ALPHABET = "אבגדהוזחטיכלמנסעפצקרשת"
FINALS = str.maketrans("ךםןףץ", "כמנפצ")
DREIDELS = {"ש": "נגהש", "פ": "נגהפ"}
SPINS = range(4, 9)
HERE = Path(__file__).resolve().parent
STORIES = HERE.parents[2] / "assignments" / "hw-hanukkah" / "stories.md"


def normalize(text: str) -> str:
    return "".join(c for c in text.translate(FINALS) if c in ALPHABET)


def load_letter(path=None) -> str:
    path = Path(path) if path else HERE / "letter.txt"
    lines = [line.strip() for line in path.read_text(encoding="utf-8").splitlines()]
    return normalize("".join(line for line in lines if line and not line.startswith("#")))


def encrypt(plaintext: str, primer: str) -> str:
    key = primer + plaintext
    return "".join(
        ALPHABET[(ALPHABET.index(c) + ALPHABET.index(key[i])) % 22]
        for i, c in enumerate(plaintext)
    )


def decrypt(ciphertext: str, primer: str) -> str:
    plain = []
    key = list(primer)
    for c in ciphertext:
        shift = ALPHABET.index(key[len(plain)])
        p = ALPHABET[(ALPHABET.index(c) - shift) % 22]
        plain.append(p)
        key.append(p)
    return "".join(plain)


def candidate_primers(dreidel_letters: str, spins: int) -> list[str]:
    return ["".join(chars) for chars in product(dreidel_letters, repeat=spins)]


def _corpus_model():
    corpus = normalize(STORIES.read_text(encoding="utf-8"))
    single = Counter(corpus)
    pairs = Counter(corpus[i:i + 2] for i in range(len(corpus) - 1))
    n = len(corpus)
    return single, pairs, n


_HEBREW_MODEL = _corpus_model()


def hebrew_score(text: str) -> float:
    text = normalize(text)
    single, pairs, n = _HEBREW_MODEL
    score = 0.0
    for c in text:
        score += __import__("math").log((single[c] + 1) / (n + 22))
    for i in range(len(text) - 1):
        denominator = single[text[i]] + 22
        score += __import__("math").log((pairs[text[i:i + 2]] + 1) / denominator)
    return score


def break_letter(ciphertext: str) -> tuple[str, str, str]:
    best = None
    for dreidel, letters in DREIDELS.items():
        for spins in SPINS:
            for primer in candidate_primers(letters, spins):
                plain = decrypt(ciphertext, primer)
                score = hebrew_score(plain)
                if best is None or score > best[0]:
                    best = (score, dreidel, primer, plain)
    return best[1], best[2], best[3]


if __name__ == "__main__":
    dreidel, primer, plaintext = break_letter(load_letter())
    print("dreidel:", dreidel, " spins:", len(primer), primer)
    print(plaintext)
