"""GPT tokenizer — progressive code-along milestones by Fang Nguyen."""

def _part_1_milestone():

    # === Part A: Strings, code points and UTF-8 bytes (0:14:56) ===
    # --- Step A1: The code point of every character ---
    # Setup context from lecture:
    # s = "안녕하세요 👋 (hello in Korean!)"
    # your code: cps, the code point of every character in s
    cps = [ord(c) for c in s]

    # --- Step A2: Encode the string to UTF-8 bytes ---
    # your code: b, the UTF-8 bytes of s as a list of integers
    b = list(s.encode())
    print(b)


