import itertools
import math
from pathlib import Path

ALPHABET = "אבגדהוזחטיכלמנסעפצקרשת"
FINALS = str.maketrans("ךםןףץ", "כמנפצ")
DREIDELS = {"ש": "נגהש", "פ": "נגהפ"}
SPINS = range(4, 9)
HERE = Path(__file__).resolve().parent
STORIES = HERE.parents[2] / "assignments" / "hw-hanukkah" / "stories.md"

_IDX = {ch: i for i, ch in enumerate(ALPHABET)}
_BIGRAM_LOG_PROBS: dict[str, float] | None = None


def normalize(text: str) -> str:
    """Keep Hebrew letters only and turn final letters into regular ones. (Ready - do not change.)"""
    return "".join(c for c in text.translate(FINALS) if c in ALPHABET)


def load_letter(path=None) -> str:
    """Read letter.txt and return the ciphertext as one string. (Ready - do not change.)"""
    path = Path(path) if path else HERE / "letter.txt"
    lines = [l.strip() for l in path.read_text(encoding="utf-8").splitlines()]
    return normalize("".join(l for l in lines if l and not l.startswith("#")))


def _get_bigram_log_probs() -> dict[str, float]:
    global _BIGRAM_LOG_PROBS
    if _BIGRAM_LOG_PROBS is not None:
        return _BIGRAM_LOG_PROBS

    corpus = ""
    if STORIES.exists():
        corpus = normalize(STORIES.read_text(encoding="utf-8"))

    counts = {a + b: 0.5 for a in ALPHABET for b in ALPHABET}
    if len(corpus) >= 2:
        for i in range(len(corpus) - 1):
            bg = corpus[i : i + 2]
            if bg in counts:
                counts[bg] += 1.0

    total = sum(counts.values())
    _BIGRAM_LOG_PROBS = {bg: math.log(cnt / total) for bg, cnt in counts.items()}
    return _BIGRAM_LOG_PROBS


def encrypt(plaintext: str, primer: str) -> str:
    """Dreidel autokey: the key is the primer (the dreidel letters) followed by the plaintext itself."""
    p = normalize(plaintext)
    k = normalize(primer) + p
    return "".join(
        ALPHABET[(_IDX[ch] + _IDX[k[i]]) % len(ALPHABET)]
        for i, ch in enumerate(p)
    )


def decrypt(ciphertext: str, primer: str) -> str:
    """The inverse of encrypt. Careful: every letter you decrypt becomes part of the key."""
    c = normalize(ciphertext)
    key = list(normalize(primer))
    plain: list[str] = []
    for i, ch in enumerate(c):
        p_ch = ALPHABET[(_IDX[ch] - _IDX[key[i]]) % len(ALPHABET)]
        plain.append(p_ch)
        key.append(p_ch)
    return "".join(plain)


def candidate_primers(dreidel_letters: str, spins: int) -> list[str]:
    """Every primer that `spins` spins of a dreidel with these 4 letters can produce."""
    letters = normalize(dreidel_letters)
    return ["".join(tup) for tup in itertools.product(letters, repeat=spins)]


def hebrew_score(text: str) -> float:
    """Higher = looks more like Hebrew. Uses log-probability of letter pairs (bigrams)."""
    t = normalize(text)
    if len(t) < 2:
        return float("-inf")
    log_probs = _get_bigram_log_probs()
    return sum(log_probs[t[i : i + 2]] for i in range(len(t) - 1)) / (len(t) - 1)


def break_letter(ciphertext: str) -> tuple[str, str, str]:
    """Full attack with no hints."""
    c = normalize(ciphertext)
    prefix_len = min(len(c), 60)
    c_prefix = c[:prefix_len]

    scored_prefixes: list[tuple[float, str, str]] = []
    seen_primers: set[str] = set()
    for spins in SPINS:
        for dreidel_key, letters in DREIDELS.items():
            for primer in candidate_primers(letters, spins):
                if primer in seen_primers:
                    continue
                seen_primers.add(primer)
                prefix_plain = decrypt(c_prefix, primer)
                p_score = hebrew_score(prefix_plain)
                scored_prefixes.append((p_score, dreidel_key, primer))

    scored_prefixes.sort(key=lambda item: item[0], reverse=True)

    best_score = float("-inf")
    best_result: tuple[str, str, str] | None = None
    for _, dreidel_key, primer in scored_prefixes[:25]:
        full_plain = decrypt(c, primer)
        full_score = hebrew_score(full_plain)
        if full_score > best_score:
            best_score = full_score
            best_result = (dreidel_key, primer, full_plain)

    if best_result is None:
        raise RuntimeError("Could not decrypt ciphertext")
    return best_result


if __name__ == "__main__":
    dreidel, primer, plaintext = break_letter(load_letter())
    print("dreidel:", dreidel, " spins:", len(primer), primer)
    print(plaintext)