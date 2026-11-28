"""Homework 3 - Vigenere and Kasiski.

All texts are uppercase A-Z only, with no spaces.
"""
from collections import Counter
from pathlib import Path

# The encrypted Vigenere text from hw3.txt, embedded so the script runs on its own.
VIGENERE_TEXT = (
    "HYGIABHFJVHRKVKFTRAKWVIGLIEWVVOVRELBXUVTYHPIGHDZVKRTTWYHBKJL"
    "SYRDFRLNJWVVHPRVGSGCYTDHBKXPSZWSUVOEJFVFQSTFWSREOCYLZUTLNYRK"
    "KQSERYSRDBICGWEIZAWHZPVOEIRPFVJODSSKKAIFQFVSBIIHRVCJHKHODVVB"
    "LLZUCTATKWEGAHRWQFWSDTOWDDZTRLFJVOEFORDCWSYRKVFYORGGKJHTERZF"
    "PNEIHLZUAEUDBUXPLCDUVUAHRWVRFIEVQOSCUDFQSUJVNVBBVXLRJSCZNZBV"
    "FOLULBVHGIGTOMHAFUAOWWVVYHTVUPVHVRVWVVAZEROHYGOOEHMTQTBCRBXC"
    "NOBLBXUZEEWAVUZEEJSIUVNYRFJGIATNOEFHRVSZPEVUCGHRMLMRQMNGLKJW"
    "CRTYIMHHYGYIMHFWNVOUHRKJLFZHZUULVVUMJRYIEJOEFSEWWPVJPNUUWTJZ"
    "OZOTFTAHVIOIOLRJWVVHVOKEOCNAERPDICJTZFSUKUTYHFRKUUEWWCVOETRO"
    "TJMIEDZCAZEEWSMGYYFQSYQTEGDDVTDAJRBTGZOVADVPZIMHHYCAMFQYJUJR"
    "RSSUQSDGDUVUJLVDBZPVRUHFKQDRZWSFPAHVPOXCPNJWIUGUTJZVFUSEVSKV"
    "NSBVICIGHNVAODWZUROZPTLMVPPVTTOIHHYCUTYRGVYOOJWOPWWLRWSSGMOI"
    "HHYGPNMHBKKVNFIQCQJKJSSFRSEDHOJWYEUWWDGDIKKGRPKWRWSICUDJKOUQ"
    "DSKKSKTHIEZOJFLLRBSUDLCRXGVCARVHVRFMACOSECJRFVGKJLTIDQBUKUIL"
    "BXVOEJWCIOAHVVARNSHRUPFTAONQKFMLSCRKCAHSKKSWKZHZQUSQHTJUSKWY"
    "NVGKZVOTYHAFTUIEJHZFLTYHARTREKVSCNZFIHGYHYUZWTIQTTYHJRNSEPHJ"
    "VTFFILRRATOIQWEIAHVHBXKUEVUGKGZTVGHYGIRZGUVDFDILJZPNHVDJPVYU"
    "TNGREYOJVWKQUERIHVTHNFWVVTAHVFVVUZCCXPDGLTJHJVTFTLHGUCFIEWVV"
    "TVODESYKUDKKSTCMEKHFZCWEEJIZPZCRQBFVMLPEIKVOEPVKZOZOWDGKVOAK"
    "WVVAZEVPHFHSYKKFFWNHKKSNCAEIWVVEHSKOSNCSLJZSIGIUZOHJQAHZFYKJ"
    "HTTDBEQUSTRICFIAIHZPFHMRJSKJLMZQHYGKEJHFKVOEKHAGGYAKXFVEHNUU"
    "CGDLLFZTIGLZZQUUWYIEJOTNLAIQWXJAMFVHFHAHVZOKGYOERIIRSAEHHZUZ"
    "ACWMRPKOEOMRUTACODRTACRQPVWZEUICIFYIENWEIZHVNSGVHNFWSSQVKFIS"
    "MGYYSRCBUOEIHOUYPTYDGYQYTERHVCIOLWSREOOEHAPIYAEGTRVOEISZRPAE"
    "UDZVOVNKUSVKUTYHMRTKTYHMVCYMPPCKJLRNDGSQYNRPSJUHGVKWUFLNZQGZ"
    "FLAERFUKUAIBZVVAEILGDWJHYDFUGYTFQCKKJEKKOECJOUHRFPLTYHDZNVTR"
    "QBFWUCVGHYCAWVZCLNKLRQRVCYLPESTCBSVRTRUARFQUKCPLNLBUVOEJFVFQ"
    "SGRURVPWRFGITGKSFPOEAAODDHFGZTYDHNGZHRUSUVOEDZWKJAHVQSZIOBFU"
    "GKJLEEJWEGLRJGSJKNNVGHYGZTRGWLOYOFIGFVOAKLHTQBLURDVPHNUFZFUL"
    "IEWSEOPNLWSJVOEUHHVEAIMHBFVPCVGHYCATYHQCQJKZQHYGOACOKRAOAUVH"
    "FRWEUDHVZHCKOMDKKNZJVK"
)

# English letter frequencies (percent), A..Z
ENGLISH_FREQ = [
    8.167, 1.492, 2.782, 4.253, 12.702, 2.228, 2.015, 6.094, 6.966, 0.153,
    0.772, 4.025, 2.406, 6.749, 7.507, 1.929, 0.095, 5.987, 6.327, 9.056,
    2.758, 0.978, 2.360, 0.150, 1.974, 0.074,
]


def load_ciphertext(path=None):
    """Read hw3.txt and return the ciphertext as one string of letters. (Ready - do not change.)"""
    path = Path(path) if path else Path(__file__).with_name("hw3.txt")
    lines = [l.strip() for l in path.read_text(encoding="utf-8").splitlines()]
    return "".join(l for l in lines if l and not l.startswith("#"))


def _shift(text: str, key: str, sign: int) -> str:
    out = []
    for i, ch in enumerate(text):
        k = ord(key[i % len(key)]) - 65
        out.append(chr((ord(ch) - 65 + sign * k) % 26 + 65))
    return "".join(out)


def encrypt(plaintext: str, key: str) -> str:
    """Vigenere encryption.  encrypt("ATTACKATDAWN", "LEMON") == "LXFOPVEFRNHR" """
    return _shift(plaintext.upper(), key.upper(), +1)


def decrypt(ciphertext: str, key: str) -> str:
    """The inverse of encrypt."""
    return _shift(ciphertext.upper(), key.upper(), -1)


def find_repeats(ciphertext: str, length: int = 3) -> dict[str, list[int]]:
    """Every sequence of `length` letters that appears at least twice."""
    positions: dict[str, list[int]] = {}
    for i in range(len(ciphertext) - length + 1):
        positions.setdefault(ciphertext[i:i + length], []).append(i)
    return {seq: pos for seq, pos in positions.items() if len(pos) >= 2}


def _distances(ciphertext: str, lengths) -> list[int]:
    """Distances between every pair of equal sequences, for several sequence lengths."""
    d = []
    for n in lengths:
        for p in find_repeats(ciphertext, n).values():
            d += [b - a for i, a in enumerate(p) for b in p[i + 1:]]
    return d


def guess_key_length(ciphertext: str, max_length: int = 12) -> int:
    """Kasiski: the key length divides the distances between repeated sequences."""
    d = _distances(ciphertext, (4, 5, 6))
    if len(d) < 5:                       # too few long repeats, add length 3
        d = _distances(ciphertext, (3, 4, 5, 6))
    if not d:
        return 2

    score = {}
    for L in range(2, max_length + 1):
        frac = sum(x % L == 0 for x in d) / len(d)
        score[L] = (frac - 1 / L) / (1 - 1 / L)   # subtract the chance level

    best = max(score.values())
    good = [L for L in score if score[L] >= 0.85 * best]
    return max(good)


def _columns(ciphertext: str, key_length: int) -> list[str]:
    return [ciphertext[i::key_length] for i in range(key_length)]


def _best_shift(column: str) -> int:
    """The shift whose decrypted column is closest to English (chi-squared)."""
    n = len(column)
    counts = Counter(column)
    best_shift, best_score = 0, float("inf")
    for s in range(26):
        score = 0.0
        for j in range(26):
            observed = counts.get(chr((j + s) % 26 + 65), 0)
            expected = ENGLISH_FREQ[j] / 100 * n
            score += (observed - expected) ** 2 / expected
        if score < best_score:
            best_shift, best_score = s, score
    return best_shift


def recover_key(ciphertext: str, key_length: int) -> str:
    """Given the key length, find the key by frequency analysis of each column."""
    return "".join(chr(_best_shift(c) + 65) for c in _columns(ciphertext, key_length))


def break_cipher(ciphertext: str) -> tuple[str, str]:
    """Full attack with no hints. Returns (key, plaintext)."""
    L = guess_key_length(ciphertext)
    key = recover_key(ciphertext, L)
    return key, decrypt(ciphertext, key)


if __name__ == "__main__":
    key, plaintext = break_cipher(VIGENERE_TEXT)
    print("key:", key)
    print(plaintext[:200])
