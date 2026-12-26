"""Hanukkah challenge - the entangled dreidels.

Copy this file to  students/studentXX/hanukkah/solution.py  and fill in the functions.
Keep the function names and parameters exactly as they are: the unit tests call them.
Texts are Hebrew letters only (22 letters), no spaces; final letters are written as regular letters.
"""
import heapq
import math
from itertools import product
from pathlib import Path

ALPHABET = "אבגדהוזחטיכלמנסעפצקרשת"          # shift of each letter = its index (א=0 ... ת=21)
FINALS = str.maketrans("ךםןףץ", "כמנפצ")
DREIDELS = {"ש": "נגהש", "פ": "נגהפ"}          # the diaspora dreidel and the Land-of-Israel dreidel
SPINS = range(4, 9)                            # the number of spins is hidden: 4 to 8
HERE = Path(__file__).resolve().parent
STORIES = HERE.parents[2] / "assignments" / "hw-hanukkah" / "stories.md"   # a Hebrew corpus you may use

_N_ALPHA = len(ALPHABET)
_CHAR_TO_IDX = {c: i for i, c in enumerate(ALPHABET)}
_MODEL_CACHE = None


def normalize(text: str) -> str:
    """Keep Hebrew letters only and turn final letters into regular ones. (Ready - do not change.)"""
    return "".join(c for c in text.translate(FINALS) if c in ALPHABET)


def load_letter(path=None) -> str:
    """Read letter.txt and return the ciphertext as one string. (Ready - do not change.)"""
    path = Path(path) if path else HERE / "letter.txt"
    lines = [l.strip() for l in path.read_text(encoding="utf-8").splitlines()]
    return normalize("".join(l for l in lines if l and not l.startswith("#")))


def encrypt(plaintext: str, primer: str) -> str:
    """Dreidel autokey: the key is the primer (the dreidel letters) followed by the plaintext itself."""
    pt = normalize(plaintext)
    pr = normalize(primer)
    key = pr + pt
    out = []
    for i, ch in enumerate(pt):
        p_idx = _CHAR_TO_IDX[ch]
        k_idx = _CHAR_TO_IDX[key[i]]
        out.append(ALPHABET[(p_idx + k_idx) % _N_ALPHA])
    return "".join(out)


def decrypt(ciphertext: str, primer: str) -> str:
    """The inverse of encrypt. Careful: every letter you decrypt becomes part of the key."""
    ct = normalize(ciphertext)
    pr = normalize(primer)
    key = [_CHAR_TO_IDX[c] for c in pr]
    out = []
    for i, ch in enumerate(ct):
        c_idx = _CHAR_TO_IDX[ch]
        k_idx = key[i]
        p_idx = (c_idx - k_idx) % _N_ALPHA
        key.append(p_idx)
        out.append(ALPHABET[p_idx])
    return "".join(out)


def candidate_primers(dreidel_letters: str, spins: int) -> list[str]:
    """Every primer that `spins` spins of a dreidel with these 4 letters can produce."""
    return ["".join(p) for p in product(dreidel_letters, repeat=spins)]


def _build_fallback_model():
    """Fallback Hebrew n-gram log-probability tables if stories.md is unavailable."""
    # Approximate normalized Hebrew letter frequencies (in ALPHABET order)
    uni_freqs = [
        0.060,  # א
        0.050,  # ב
        0.013,  # ג
        0.028,  # ד
        0.090,  # ה
        0.105,  # ו
        0.012,  # ז
        0.022,  # ח
        0.012,  # ט
        0.110,  # י
        0.035,  # כ
        0.075,  # ל
        0.080,  # מ
        0.048,  # נ
        0.016,  # ס
        0.028,  # ע
        0.020,  # פ
        0.014,  # צ
        0.024,  # ק
        0.058,  # ר
        0.045,  # ש
        0.055,  # ת
    ]
    log_p1 = [math.log(p) for p in uni_freqs]

    common_bigrams = [
        "את", "של", "על", "אל", "כי", "לא", "המ", "הו", "ות", "ימ", "יה", "וה",
        "לה", "שה", "הת", "מת", "הל", "ול", "הי", "ני", "לי", "רי", "בי", "תי",
        "מי", "אי", "יש", "אנ", "מנ", "לנ", "בנ", "שנ", "תנ", "ינ", "הנ", "הם",
        "בו", "לו", "מו", "נו", "רו", "שו", "תו", "יו", "כו", "או", "כל", "גם",
        "אם", "עד", "או", "רק", "מה", "הא", "וא", "בא", "לא", "מא", "כא", "שא",
        "בר", "מר", "אר", "דר", "שר", "תר", "קר", "חר", "פר", "הכ", "הב", "הש",
        "לח", "מח", "אח", "יח", "שמ", "עמ", "מל", "הר", "דב", "ספ", "כת", "חנ",
    ]
    rare_bigrams = [
        "גג", "זז", "טט", "צצ", "פפ", "קק", "סס", "שש", "גז", "זג", "טז", "זט",
        "גט", "טג", "צט", "טצ", "צז", "זצ", "גצ", "צג", "טק", "טפ",
    ]

    p2 = [[uni_freqs[b] for b in range(_N_ALPHA)] for _ in range(_N_ALPHA)]
    for bg in common_bigrams:
        nbg = normalize(bg)
        if len(nbg) == 2:
            a, b = _CHAR_TO_IDX[nbg[0]], _CHAR_TO_IDX[nbg[1]]
            p2[a][b] *= 2.8
    for bg in rare_bigrams:
        nbg = normalize(bg)
        if len(nbg) == 2:
            a, b = _CHAR_TO_IDX[nbg[0]], _CHAR_TO_IDX[nbg[1]]
            p2[a][b] *= 0.2

    for a in range(_N_ALPHA):
        s = sum(p2[a])
        p2[a] = [x / s for x in p2[a]]
    log_p2 = [[math.log(p2[a][b]) for b in range(_N_ALPHA)] for a in range(_N_ALPHA)]

    common_trigrams = [
        "אתה", "אשר", "היה", "הוא", "היא", "אנו", "לכם", "להם", "אלי", "עלי",
        "שלי", "אתם", "אות", "יונ", "ונת", "נתנ", "יהו", "הוד", "מתת", "תיה",
        "שמע", "מעו", "אלע", "לעז", "מכב", "ירו", "רוש", "שלי", "מלח", "לחמ",
        "מלך", "חיל", "עיר", "הרי", "ימי", "יום", "בית", "מקד", "קדש", "כהן",
        "לוח", "וחמ", "מחנ", "אחי", "דבר", "שלח", "כתב", "ספר", "מגי", "גיל",
        "סבי", "ביב", "התפ", "התג", "בני", "ואת", "כאש", "לפנ", "אחר", "תחת",
        "נלח", "נצה", "חזק", "אמץ", "עמד", "הלך", "אמר", "עשה", "נתן", "לקח",
        "יום", "ליל", "שנה", "אות", "הםו", "ותם", "יהם", "ותי", "כים", "לים",
    ]
    trigram_set = set()
    for tg in common_trigrams:
        ntg = normalize(tg)
        if len(ntg) == 3:
            trigram_set.add((_CHAR_TO_IDX[ntg[0]], _CHAR_TO_IDX[ntg[1]], _CHAR_TO_IDX[ntg[2]]))

    def score_trigram(a: int, b: int, c: int) -> float:
        base = log_p2[b][c]
        return base + (1.2 if (a, b, c) in trigram_set else 0.0)

    return log_p1, log_p2, score_trigram


def _get_model():
    """Lazily load and cache the Hebrew n-gram model (from stories.md if available)."""
    global _MODEL_CACHE
    if _MODEL_CACHE is not None:
        return _MODEL_CACHE

    try:
        stories_exists = STORIES.exists()
    except OSError:
        stories_exists = False

    if not stories_exists:
        _MODEL_CACHE = _build_fallback_model()
        return _MODEL_CACHE

    corpus = normalize(STORIES.read_text(encoding="utf-8"))
    if len(corpus) < 100:
        _MODEL_CACHE = _build_fallback_model()
        return _MODEL_CACHE

    idx = [_CHAR_TO_IDX[c] for c in corpus]
    n = len(idx)

    c1 = [0] * _N_ALPHA
    c2 = [[0] * _N_ALPHA for _ in range(_N_ALPHA)]
    c3 = [[[0] * _N_ALPHA for _ in range(_N_ALPHA)] for _ in range(_N_ALPHA)]

    for i, a in enumerate(idx):
        c1[a] += 1
        if i >= 1:
            c2[idx[i - 1]][a] += 1
        if i >= 2:
            c3[idx[i - 2]][idx[i - 1]][a] += 1

    p1 = [(c1[a] + 1.0) / (n + _N_ALPHA) for a in range(_N_ALPHA)]
    log_p1 = [math.log(x) for x in p1]

    alpha2 = 5.0
    p2 = [[0.0] * _N_ALPHA for _ in range(_N_ALPHA)]
    log_p2 = [[0.0] * _N_ALPHA for _ in range(_N_ALPHA)]
    for a in range(_N_ALPHA):
        row_sum = sum(c2[a])
        denom = row_sum + alpha2
        for b in range(_N_ALPHA):
            prob = (c2[a][b] + alpha2 * p1[b]) / denom
            p2[a][b] = prob
            log_p2[a][b] = math.log(prob)

    alpha3 = 3.0
    log_p3 = [[[0.0] * _N_ALPHA for _ in range(_N_ALPHA)] for _ in range(_N_ALPHA)]
    for a in range(_N_ALPHA):
        for b in range(_N_ALPHA):
            ab_sum = sum(c3[a][b])
            denom = ab_sum + alpha3
            for c in range(_N_ALPHA):
                prob = (c3[a][b][c] + alpha3 * p2[b][c]) / denom
                log_p3[a][b][c] = math.log(prob)

    def score_trigram(a: int, b: int, c: int) -> float:
        return log_p3[a][b][c]

    _MODEL_CACHE = (log_p1, log_p2, score_trigram)
    return _MODEL_CACHE


def hebrew_score(text: str) -> float:
    """Higher = looks more like Hebrew (2-letter bigram log-probability)."""
    t = normalize(text)
    if not t:
        return -10.0
    log_p1, log_p2, _ = _get_model()
    idx = [_CHAR_TO_IDX[c] for c in t]
    if len(idx) == 1:
        return log_p1[idx[0]]
    return sum(log_p2[idx[i - 1]][idx[i]] for i in range(1, len(idx))) / (len(idx) - 1)   
    if not t:
        return -10.0

    log_p1, log_p2, score_trigram = _get_model()
    idx = [_CHAR_TO_IDX[c] for c in t]
    n = len(idx)

    if n == 1:
        return log_p1[idx[0]]

    total = log_p1[idx[0]] + 0.3 * log_p1[idx[1]] + 0.7 * log_p2[idx[0]][idx[1]]
    for i in range(2, n):
        a, b, c = idx[i - 2], idx[i - 1], idx[i]
        total += 0.1 * log_p1[c] + 0.35 * log_p2[b][c] + 0.55 * score_trigram(a, b, c)

    return total / n


def break_letter(ciphertext: str) -> tuple[str, str, str]:
    """Full attack with no hints.

    You do not know the dreidel, and you do not know how many times it was spun (4 to 8).
    Returns (dreidel, primer, plaintext), where dreidel is "ש" or "פ":
    the 4th letter of the dreidel that the brothers used, and len(primer) is the number of spins.
    """
    ct = normalize(ciphertext)
    if not ct:
        raise ValueError("Ciphertext is empty")

    log_p1, log_p2, _ = _get_model()
    ct_idx = [_CHAR_TO_IDX[c] for c in ct]
    n = len(ct_idx)
    all_letters = sorted(set("".join(DREIDELS.values())))

    shortlist = []
    for spins in SPINS:
        # Precompute decrypted columns for each residue class j and each possible dreidel letter
        col = [{} for _ in range(spins)]
        uni_score = [{} for _ in range(spins)]
        for j in range(spins):
            for ch in all_letters:
                k = _CHAR_TO_IDX[ch]
                dec = []
                u = 0.0
                for pos in range(j, n, spins):
                    p = (ct_idx[pos] - k) % _N_ALPHA
                    dec.append(p)
                    u += log_p1[p]
                    k = p
                col[j][ch] = dec
                uni_score[j][ch] = u

        # Precompute exact bigram score contributions between adjacent columns
        pair_score = [{} for _ in range(spins)]
        for j in range(spins):
            next_j = (j + 1) % spins
            ps_j = {}
            for a in all_letters:
                col_a = col[j][a]
                ps_a = {}
                for b in all_letters:
                    col_b = col[next_j][b]
                    if j < spins - 1:
                        m = len(col_b)
                        ps_a[b] = sum(log_p2[col_a[t]][col_b[t]] for t in range(m))
                    else:
                        m = max(0, len(col_b) - 1)
                        ps_a[b] = sum(log_p2[col_a[t]][col_b[t + 1]] for t in range(m))
                ps_j[a] = ps_a
            pair_score[j] = ps_j

        # Score all candidate primers for each dreidel in O(spins) lookups per primer
        for dreidel_id, dreidel_letters in DREIDELS.items():
            scored = []
            for primer in candidate_primers(dreidel_letters, spins):
                s = 0.0
                for j in range(spins):
                    a = primer[j]
                    b = primer[(j + 1) % spins]
                    s += 0.2 * uni_score[j][a] + pair_score[j][a][b]
                scored.append((s, dreidel_id, primer))
            shortlist.extend(heapq.nlargest(40, scored, key=lambda item: item[0]))

    # Re-rank the top candidates using the full trigram hebrew_score
    best_score = float("-inf")
    best_result = None
    for _, dreidel_id, primer in shortlist:
        pt = decrypt(ct, primer)
        sc = hebrew_score(pt)
        if sc > best_score:
            best_score = sc
            best_result = (dreidel_id, primer, pt)

    return best_result


if __name__ == "__main__":
    dreidel, primer, plaintext = break_letter(load_letter())
    print("dreidel:", dreidel, " spins:", len(primer), primer)
    print(plaintext)