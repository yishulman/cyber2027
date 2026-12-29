"""Homework 4 - Eve can't read, but she can write.

Copy this file to  students/studentXX/hw4/solution.py  and fill in the functions.
Keep the function names and parameters exactly as they are: the unit tests call them.
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
ACCOUNT_OFFSET = 0

EMBEDDED_HW4 = """\
# Homework 4 - student06
# Each ciphertext is a payment order encrypted with a one-time pad. Bytes in hex.

[stage A - XOR checksum]
ciphertext: a2 fb b4 29 b4 8c 1a dc 7b 28 aa 0a 81 e7 08 8d 0b 4f fc f5 ea e6 d8 5a 81 94 da 36 e0 be a1 6c da 45 a2 05 18 20 26 54 6a cf 6a b7 21 d3 cf b6 65 6d 80 b1 f6 2a
bob_account: 1394
eve_account: 1263

[stage B - SUM checksum]
ciphertext: 76 4a 46 27 c9 21 dd 13 c6 ea 90 40 1c 3b 29 a8 7d 84 9c c0 77 fd 33 35 61 c5 9d 14 60 b5 fc 9f a1 19 f6 21 69 1d fa 23 c2 2d e3 18 00 b1 7e 0e b8 16 c8 60 1b 2a
bob_account: 1674
eve_account: 4383
"""


def _parse_hw4(text: str) -> dict:
    stages, cur = {}, None
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("[stage A"):
            cur = stages.setdefault("A", {})
        elif line.startswith("[stage B"):
            cur = stages.setdefault("B", {})
        elif cur is not None and ":" in line and not line.startswith("#"):
            k, v = line.split(":", 1)
            cur[k.strip()] = v.strip()
    for s in stages.values():
        s["ciphertext"] = bytes.fromhex(s["ciphertext"])
    return stages


def load_hw4(path=None) -> dict:
    """Load hw4 data from embedded text by default, or from `path` if given."""
    if path is None:
        return _parse_hw4(EMBEDDED_HW4)
    return _parse_hw4(Path(path).read_text(encoding="utf-8"))


def account_offset() -> int:
    """The position of the first digit of the account number in the encrypted message."""
    return ACCOUNT_OFFSET


def forge_xor(ciphertext: bytes, bob_account: str, eve_account: str) -> bytes:
    """Stage A: return a ciphertext that the bank decrypts to the same order, paid to eve_account,
    with a valid XOR checksum. You do not know the key, and you do not know the amount."""
    bob_bytes = bob_account.encode("ascii")
    eve_bytes = eve_account.encode("ascii")
    if len(bob_bytes) != len(eve_bytes):
        raise ValueError("bob_account and eve_account must have the same length")

    offset = account_offset()
    forged = bytearray(ciphertext)

    checksum_delta = 0
    for i, (b_byte, e_byte) in enumerate(zip(bob_bytes, eve_bytes)):
        delta = b_byte ^ e_byte
        forged[offset + i] ^= delta
        checksum_delta ^= delta

    forged[-1] ^= checksum_delta
    return bytes(forged)


def forge_sum(ciphertext: bytes, bob_account: str, eve_account: str):
    """Stage B: the same, but the checksum is the SUM of the bytes mod 256.
    Return the forged ciphertext, or None if you cannot be sure the bank will accept it."""
    _ = (ciphertext, bob_account, eve_account)
    return None


def key_for(ciphertext: bytes, message: bytes) -> bytes:
    """The key that makes `ciphertext` decrypt to `message` (same length)."""
    if len(ciphertext) != len(message):
        raise ValueError("ciphertext and message must have the same length")
    return bytes(c ^ m for c, m in zip(ciphertext, message))


if __name__ == "__main__":
    s = load_hw4()
    print("A:", forge_xor(s["A"]["ciphertext"], s["A"]["bob_account"], s["A"]["eve_account"]).hex(" "))
    b = forge_sum(s["B"]["ciphertext"], s["B"]["bob_account"], s["B"]["eve_account"])
    print("B:", b.hex(" ") if b else None)
