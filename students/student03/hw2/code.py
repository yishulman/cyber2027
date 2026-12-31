
from collections import Counter
import string

cipher = """PASTE YOUR CIPHERTEXT HERE"""


english_frequency = "ETAOINSHRDLCUMWFGYPBVKJXQZ"


def frequency_breaker(cipher):


    letters = [
        char for char in cipher.upper()
        if char in string.ascii_uppercase
    ]

    counts = Counter(letters)

    sorted_cipher = sorted(
        counts,
        key=lambda letter: (-counts[letter], letter)
    )


    mapping = {}

    for i, letter in enumerate(sorted_cipher):
        mapping[letter] = english_frequency[i]


    translation = str.maketrans(mapping)

    decoded = cipher.upper().translate(translation)

    return decoded, mapping, counts


decoded, key, counts = frequency_breaker(cipher)

print("----- תדירות האותיות -----")

for letter, count in counts.most_common():
    print(f"{letter}: {count}")

print("\n----- מפתח ההחלפה שנמצא -----")

for encrypted, original in key.items():
    print(f"{encrypted} -> {original}")

print("\n----- הטקסט המפוענח -----")

print(decoded)
