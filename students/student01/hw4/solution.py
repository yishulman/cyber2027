"""Homework 4 - Eve can't read, but she can write."""
from pathlib import Path


HERE = Path(__file__).resolve().parent


def load_hw4(path=None) -> dict:
    path = Path(path) if path else HERE / "hw4.txt"
    stages, cur = {}, None
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line.startswith("[stage A"):
            cur = stages.setdefault("A", {})
        elif line.startswith("[stage B"):
            cur = stages.setdefault("B", {})
        elif cur is not None and ":" in line and not line.startswith("#"):
            k, v = line.split(":", 1)
            cur[k.strip()] = v.strip()
    for stage in stages.values():
        stage["ciphertext"] = bytes.fromhex(stage["ciphertext"])
    return stages


def account_offset() -> int:
    return len("העבר 0000000 ₪ לחשבון ".encode("utf-8"))


def forge_xor(ciphertext: bytes, bob_account: str, eve_account: str) -> bytes:
    forged = bytearray(ciphertext)
    offset = account_offset()
    checksum_fix = 0
    for i, (bob, eve) in enumerate(zip(bob_account.encode("ascii"), eve_account.encode("ascii"))):
        delta = bob ^ eve
        forged[offset + i] ^= delta
        checksum_fix ^= delta
    forged[-1] ^= checksum_fix
    return bytes(forged)


def forge_sum(ciphertext: bytes, bob_account: str, eve_account: str):
    bob_bytes = bob_account.encode("ascii")
    eve_bytes = eve_account.encode("ascii")
    if sum(bob_bytes) % 256 != sum(eve_bytes) % 256:
        return None
    forged = bytearray(ciphertext)
    offset = account_offset()
    for i, (bob, eve) in enumerate(zip(bob_bytes, eve_bytes)):
        forged[offset + i] ^= bob ^ eve
    return bytes(forged)


def key_for(ciphertext: bytes, message: bytes) -> bytes:
    if len(ciphertext) != len(message):
        raise ValueError("ciphertext and message must have the same length")
    return bytes(c ^ m for c, m in zip(ciphertext, message))


if __name__ == "__main__":
    stages = load_hw4()
    print("A:", forge_xor(stages["A"]["ciphertext"], stages["A"]["bob_account"], stages["A"]["eve_account"]).hex(" "))
    b = forge_sum(stages["B"]["ciphertext"], stages["B"]["bob_account"], stages["B"]["eve_account"])
    print("B:", b.hex(" ") if b else None)
