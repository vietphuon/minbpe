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


def _part_2_milestone():

    # === Part B: Count pairs and merge the top pair (0:27:03) ===
    # --- Step B1: Turn the text into a list of byte values ---
    # Setup context from lecture:
    # text = "the cat sat on the mat. the cat ate the rat, then the rat sat on the hat. 안녕하세요 👋"
    # your code: tokens, the text as a list of byte values
    tokens = list(text.encode())

    # --- Step B2: get_stats: count each consecutive pair ---
    print(tokens)

    def get_stats(ids):
        counts = {}
        # your code: count each consecutive pair in ids

        for x, y in zip(ids, ids[1:]):
            print(x, y)
            if (x, y) not in counts:
                counts[(x, y)] = 0
            counts[(x, y)] += 1
        return counts

    # --- Step B3: Find the most common pair ---
    stats = get_stats(tokens)
    # your code: top_pair, the most common pair
    print(stats)
    top_pair = max(stats, key=lambda x: stats[x])
    print(top_pair)

    # --- Step B4: merge: swap each match of the pair for a new id ---
    def merge(ids, pair, idx):
        newids = []
        i = 0
        # your code: the while loop that swaps each match of pair for idx
        print(ids, pair, idx)
        while True:
            print(i, newids)
            if i == len(ids):
                break
            if i+1 == len(ids):
                newids.append(ids[i])
                break
            if (ids[i], ids[i+1]) == pair:
                newids.append(idx)
                i += 2
            else:
                newids.append(ids[i])
                i += 1
            print("->", i, newids)
        return newids


def _part_3_milestone():

    # === Part C: The BPE training loop (0:34:58) ===
    # --- Step C1: Pick the vocab size and copy the tokens ---
    # your code: vocab_size, num_merges and a copy of tokens called ids
    import copy

    vocab_size = 266
    num_merges = 10
    ids = copy.deepcopy(tokens)

    # --- Step C2: The training loop: merge the top pair again and again ---
    merges = {}  # (int, int) -> int
    print(ids, '\n', num_merges)
    for i in range(num_merges):
        # your code: count, pick the top pair, merge it into a new id, and save the merge
        stats = get_stats(ids)
        print(stats)
        top_pair = max(stats, key=lambda x:stats[x])
        print(top_pair)
        merges[top_pair] = 256 + i
        ids = merge(ids, top_pair, 256 + i)
        print(ids)

    # --- Step C3: The compression ratio ---
    # your code: ratio, the compression ratio
    ratio = len(tokens) / len(ids)


def _part_4_milestone():

    # === Part D: decode and encode (0:42:48) ===
    # --- Step D1: Build the vocab from the merges ---
    # your code: vocab, from id to bytes
    vocab = {idx: bytes([idx]) for idx in range(256)}
    # print(vocab)
    for pair, id in merges.items():
        vocab[id] = vocab[pair[0]] + vocab[pair[1]]
    print(vocab)

    # --- Step D2: decode: from ids to text ---
    def decode(ids):
        # given ids (list of integers), return Python string
        # your code: join the bytes of each id, then decode them to text
        text = ''.join([vocab[id].decode(errors='replace') for id in ids])
        print(text)
        return text

    # --- Step D3: encode: merge the earliest learned pair first ---
    def encode(text):
        # given a string, return list of integers (the tokens)
        tokens = list(text.encode("utf-8"))
        while len(tokens) >= 2:
            stats = get_stats(tokens)
            # your code: pair, the pair with the lowest merge id; stop when it is not a merge
            pair = min(stats, key=lambda x: merges.get(x, float('inf')))
            print(stats, '\n', pair, '\n', merges, '\n')
            if pair not in merges:
                break
            idx = merges[pair]
            tokens = merge(tokens, pair, idx)
        return tokens


def _part_5_milestone():

    # === Part E: GPT-2 vs GPT-4 regex split and tiktoken (0:57:37) ===
    # --- Step E1: The GPT-2 split pattern ---
    # Setup context from lecture:
    # import regex as re
    # your code: gpt2pat, the GPT-2 split pattern
    gpt2pat = re.compile(r"""'m|'s|'re|'ll|'ve|'d|'t| ?\p{L}+| ?\p{N}+| ?[^\s\p{L}\p{N}]+|\s+(?!\S)|\s+""")
    print(re.findall(gpt2pat, "He's a cat sat on!!!!?"))

    # --- Step E2: tiktoken: GPT-2 and GPT-4 on the same string ---
    # your code: ids_gpt2 and ids_gpt4, the same string in both tokenizers
    text = "    hello world!!!"
    enc = tiktoken.get_encoding('gpt2')
    ids_gpt2 = enc.encode(text)
    enc = tiktoken.get_encoding('cl100k_base')
    ids_gpt4 = enc.encode(text)

    # --- Step E3: Upgrade GPT-2 regex to GPT-4 (cl100k_base) ---
    # your code: gpt4pat, the GPT-4 (cl100k_base) split pattern
    gpt4pat = re.compile(r"""(?i:'re|'s|'m|'ve|'t|'d|'ll)|[^\r\n\p{L}\p{N}]?+\p{L}+|\p{N}{1,3}| ?[^\s\p{L}\p{N}]++[\r\n]*|\s*[\r\n]|\s+(?!\S)|\s+""")


def _part_6_milestone():

    # === Part F: Special tokens (1:18:26) ===
    # --- Step F1: Encode text that holds the end-of-text token ---
    # Setup context from lecture:
    # import tiktoken
    # enc = tiktoken.get_encoding("gpt2")
    # your code: ids, with the special token allowed
    ids = enc.encode("hello<|endoftext|>world", allowed_special='all')

    # --- Step F2: Fork cl100k_base and add two special tokens ---
    enc = tiktoken.Encoding(
        name="cl100k_im",
        pat_str=cl100k_base._pat_str,
        mergeable_ranks=cl100k_base._mergeable_ranks,
        # your code: special_tokens, the old ones plus <|im_start|> = 100264 and <|im_end|> = 100265
        special_tokens= {
            **tiktoken.get_encoding('cl100k_base')._special_tokens,
            "<|im_start|>": 100264,
            "<|im_end|>": 100265
        }
    )
    # print(**tiktoken.get_encoding('cl100k_base')._special_tokens)


