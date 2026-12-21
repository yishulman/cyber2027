f = open("hw2.txt", encoding="utf-8")
lines = f.readlines()
f.close()

cipher = lines[3].strip()

print(cipher[:100]) 
print(len(cipher))

counts = {}
for ch in cipher:
    if ch ==" ":
        continue
    if ch in counts:
        counts[ch] = counts[ch] + 1
    else:
        counts[ch] = 1

total = sum(counts.values())
print("Total number of characters:", total)

ordered_counts = sorted(counts.items(), key=lambda pair: pair[1], reverse=True)

for letter ,n in ordered_counts:
    percent = n / total * 100
    print(letter, n, round(percent, 1),"%")

 # this point the letter that appeared most, with a significant win rate above the second-favorite, is J so most probably J is E. 

words = cipher.split()
print(len(words), "words")

counts_words = {}
for word in words:
    if word in counts_words:
        counts_words[word] = counts_words[word] + 1
    else:
        counts_words[word] = 1

print(" \n \n")

print ("Most common words:")
ordered_counts_words = sorted(counts_words.items(), key=lambda pair: pair[1], reverse=True)
for word, n in ordered_counts_words[:10]:
    percent = n / len(words) * 100
    print(word, n,"||" ,round(percent, 1),"%")  
    
# At this point I'm pretty sure I figured out that GVJ equals the 

guess = {
    "J": "E",
    "G": "T",
    "V": "H",
    "N": "A",
    "R": "O",
    "U": "N",
    "P": "D",
    "T": "Y",
}

def partial_decrypt(text, key):
    result = ""
    for ch in text:
        if ch in key:
            result += key[ch]
        elif ch == " ":
            result += "  "
        else:
            result += "_"
    return result

print(" \n \n")
print("Partial decryption")
print(partial_decrypt(cipher[:],guess))

# At this stage I'm just trying slowly but surely to figure out words. 
