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


def _part_7_milestone():

    # === Part G: minbpe: train and encode chunk by chunk (1:25:29) ===
    # --- Step G1: Train BPE chunk by chunk ---
    class RegexTokenizer(Tokenizer):

        def __init__(self, pattern=None):
            super().__init__()
            self.pattern = GPT4_SPLIT_PATTERN if pattern is None else pattern
            self.compiled_pattern = re.compile(self.pattern)
            self.special_tokens = {}
            self.inverse_special_tokens = {}

        def train(self, text, vocab_size, verbose=False):
            assert vocab_size >= 256
            num_merges = vocab_size - 256

            # split the text up into text chunks
            text_chunks = re.findall(self.compiled_pattern, text)

            # input text preprocessing
            ids = [list(ch.encode("utf-8")) for ch in text_chunks]

            # iteratively merge the most common pairs to create new tokens
            merges = {} # (int, int) -> int
            vocab = {idx: bytes([idx]) for idx in range(256)} # idx -> bytes
            for i in range(num_merges):
                # count the number of times every consecutive pair appears
                # your code: stats, the pair counts added up over all chunks
                # print(i, text_chunks, ids, '\n', type(ids), type(ids[0]))
                stats = {}
                for chunk_id in ids:
                    get_stats(chunk_id, stats)
                # find the pair with the highest count
                pair = max(stats, key=stats.get)
                # mint a new token: assign it the next available id
                idx = 256 + i
                # replace all occurrences of pair in ids with idx
                # your code: merge the pair inside each chunk
                # for i, chunk_id in enumerate(ids):
                #    new_id = merge(chunk_id, pair, idx)
                #    ids[i] = new_id
                ids = [merge(id, pair, idx) for id in ids]
                # save the merge
                merges[pair] = idx
                vocab[idx] = vocab[pair[0]] + vocab[pair[1]]

            # save class variables
            self.merges = merges # used in encode()
            self.vocab = vocab   # used in decode()

    # --- Step G2: Encode chunk by chunk, then join the ids ---
    class RegexTokenizer(Tokenizer):

        def __init__(self, pattern=None):
            super().__init__()
            self.pattern = GPT4_SPLIT_PATTERN if pattern is None else pattern
            self.compiled_pattern = re.compile(self.pattern)
            self.special_tokens = {}
            self.inverse_special_tokens = {}

        def train(self, text, vocab_size, verbose=False):
            assert vocab_size >= 256
            num_merges = vocab_size - 256

            # split the text up into text chunks
            text_chunks = re.findall(self.compiled_pattern, text)

            # input text preprocessing
            ids = [list(ch.encode("utf-8")) for ch in text_chunks]

            # iteratively merge the most common pairs to create new tokens
            merges = {} # (int, int) -> int
            vocab = {idx: bytes([idx]) for idx in range(256)} # idx -> bytes
            for i in range(num_merges):
                # count the number of times every consecutive pair appears
                stats = {}
                for chunk_ids in ids:
                    # passing in stats will update it in place, adding up counts
                    get_stats(chunk_ids, stats)
                # find the pair with the highest count
                pair = max(stats, key=stats.get)
                # mint a new token: assign it the next available id
                idx = 256 + i
                # replace all occurrences of pair in ids with idx
                ids = [merge(chunk_ids, pair, idx) for chunk_ids in ids]
                # save the merge
                merges[pair] = idx
                vocab[idx] = vocab[pair[0]] + vocab[pair[1]]

            # save class variables
            self.merges = merges # used in encode()
            self.vocab = vocab   # used in decode()

        def decode(self, ids):
            # given ids (list of integers), return Python string
            part_bytes = []
            for idx in ids:
                if idx in self.vocab:
                    part_bytes.append(self.vocab[idx])
                elif idx in self.inverse_special_tokens:
                    part_bytes.append(self.inverse_special_tokens[idx].encode("utf-8"))
                else:
                    raise ValueError(f"invalid token id: {idx}")
            text_bytes = b"".join(part_bytes)
            text = text_bytes.decode("utf-8", errors="replace")
            return text

        def _encode_chunk(self, text_bytes):
            # return the token ids
            # let's begin. first, convert all bytes to integers in range 0..255
            ids = list(text_bytes)
            while len(ids) >= 2:
                # find the pair with the lowest merge index
                stats = get_stats(ids)
                pair = min(stats, key=lambda p: self.merges.get(p, float("inf")))
                if pair not in self.merges:
                    break # nothing else can be merged anymore
                # otherwise let's merge the best pair (lowest merge index)
                idx = self.merges[pair]
                ids = merge(ids, pair, idx)
            return ids

        def encode_ordinary(self, text):
            """Encoding that ignores any special tokens."""
            # split text into chunks of text by categories defined in regex pattern
            text_chunks = re.findall(self.compiled_pattern, text)
            # all chunks of text are encoded separately, then results are joined
            ids = []
            # your code: encode each chunk on its own and add its ids to ids
            print(text_chunks)
            for chunk in text_chunks:
                ids.extend(self._encode_chunk(chunk.encode("utf-8")))
            print(ids)
            return ids

    # --- Step G3: encode: split out special tokens before BPE ---
    class RegexTokenizer(Tokenizer):

        def __init__(self, pattern=None):
            super().__init__()
            self.pattern = GPT4_SPLIT_PATTERN if pattern is None else pattern
            self.compiled_pattern = re.compile(self.pattern)
            self.special_tokens = {}
            self.inverse_special_tokens = {}

        def train(self, text, vocab_size, verbose=False):
            assert vocab_size >= 256
            num_merges = vocab_size - 256

            # split the text up into text chunks
            text_chunks = re.findall(self.compiled_pattern, text)

            # input text preprocessing
            ids = [list(ch.encode("utf-8")) for ch in text_chunks]

            # iteratively merge the most common pairs to create new tokens
            merges = {} # (int, int) -> int
            vocab = {idx: bytes([idx]) for idx in range(256)} # idx -> bytes
            for i in range(num_merges):
                # count the number of times every consecutive pair appears
                stats = {}
                for chunk_ids in ids:
                    # passing in stats will update it in place, adding up counts
                    get_stats(chunk_ids, stats)
                # find the pair with the highest count
                pair = max(stats, key=stats.get)
                # mint a new token: assign it the next available id
                idx = 256 + i
                # replace all occurrences of pair in ids with idx
                ids = [merge(chunk_ids, pair, idx) for chunk_ids in ids]
                # save the merge
                merges[pair] = idx
                vocab[idx] = vocab[pair[0]] + vocab[pair[1]]

            # save class variables
            self.merges = merges # used in encode()
            self.vocab = vocab   # used in decode()

        def register_special_tokens(self, special_tokens):
            self.special_tokens = special_tokens
            self.inverse_special_tokens = {v: k for k, v in special_tokens.items()}

        def decode(self, ids):
            # given ids (list of integers), return Python string
            part_bytes = []
            for idx in ids:
                if idx in self.vocab:
                    part_bytes.append(self.vocab[idx])
                elif idx in self.inverse_special_tokens:
                    part_bytes.append(self.inverse_special_tokens[idx].encode("utf-8"))
                else:
                    raise ValueError(f"invalid token id: {idx}")
            text_bytes = b"".join(part_bytes)
            text = text_bytes.decode("utf-8", errors="replace")
            return text

        def _encode_chunk(self, text_bytes):
            # return the token ids
            # let's begin. first, convert all bytes to integers in range 0..255
            ids = list(text_bytes)
            while len(ids) >= 2:
                # find the pair with the lowest merge index
                stats = get_stats(ids)
                pair = min(stats, key=lambda p: self.merges.get(p, float("inf")))
                if pair not in self.merges:
                    break # nothing else can be merged anymore
                # otherwise let's merge the best pair (lowest merge index)
                idx = self.merges[pair]
                ids = merge(ids, pair, idx)
            return ids

        def encode_ordinary(self, text):
            """Encoding that ignores any special tokens."""
            # split text into chunks of text by categories defined in regex pattern
            text_chunks = re.findall(self.compiled_pattern, text)
            # all chunks of text are encoded separately, then results are joined
            ids = []
            for chunk in text_chunks:
                chunk_bytes = chunk.encode("utf-8") # raw bytes
                chunk_ids = self._encode_chunk(chunk_bytes)
                ids.extend(chunk_ids)
            return ids

        def encode(self, text, allowed_special="none_raise"):
            special = None
            if allowed_special == "all":
                special = self.special_tokens
            elif allowed_special == "none":
                special = {}
            elif allowed_special == "none_raise":
                special = {}
                assert all(token not in text for token in self.special_tokens)
            elif isinstance(allowed_special, set):
                special = {k: v for k, v in self.special_tokens.items() if k in allowed_special}
            else:
                raise ValueError(f"allowed_special={allowed_special} not understood")
            if not special:
                return self.encode_ordinary(text)
            # your code: split text on the escaped special tokens, then encode each part
            print(special)
            specialpat = re.compile("(" + r"|".join(re.escape(k) for k in special) + ")")
            # text_chunks = re.findall(specialpat, text)
            text_chunks = re.split(specialpat, text)
            print(text, text_chunks)
            ids = []
            for chunk in text_chunks:
                if chunk in special:
                    ids.append(special[chunk])
                    print(special[chunk])
                else:
                    ids.extend(self._encode_chunk(chunk.encode("utf-8")))
            return ids


def _part_8_milestone():

    # === Part H: GPT4Tokenizer: recover merges and byte shuffle (1:25:51) ===
    # --- Step H1: recover_merges: rebuild GPT-4 merges from tiktoken ---
    # Setup context from lecture:
    # import tiktoken
    # 
    # def bpe(mergeable_ranks, token, max_rank):
    #     # helper used to reconstruct the merge tree of a merged byte sequence
    #     parts = [bytes([b]) for b in token]
    #     while True:
    #         min_idx = None
    #         min_rank = None
    #         for i, pair in enumerate(zip(parts[:-1], parts[1:])):
    #             rank = mergeable_ranks.get(pair[0] + pair[1])
    #             if rank is not None and (min_rank is None or rank < min_rank):
    #                 min_idx = i
    #                 min_rank = rank
    #         if min_rank is None or (max_rank is not None and min_rank >= max_rank):
    #             break
    #         parts = parts[:min_idx] + [parts[min_idx] + parts[min_idx + 1]] + parts[min_idx + 2:]
    #     return parts
    # 
    # enc = tiktoken.get_encoding("cl100k_base")
    def recover_merges(mergeable_ranks):
        merges = {}
        # your code: recover each (ix0, ix1) -> rank merge from mergeable_ranks
        # print(mergeable_ranks.items())
        # token = b'abc'
        # print([bytes([b]) for b in token])
        # (ix0, ix1) -> rank
        for byte_token, rank in mergeable_ranks.items():
            # check byte is multi-byte?
            # b'abc' -> parts ['a', 'b', 'c'] -> parts ['ab', 'c']
            parents = bpe(mergeable_ranks, byte_token, max_rank=rank)
            if len(parents) < 2:
                continue
            elif len(parents) == 2:
                parent_a, parent_b = parents
            else:
                raise Exception("WTF")
            print(parent_a, parent_b, rank, parent_a.decode("utf-8", errors="replace"), mergeable_ranks[parent_a])

            merges[(mergeable_ranks[parent_a], mergeable_ranks[parent_b])] = rank
        return merges

    # --- Step H2: GPT4Tokenizer: byte shuffle to match tiktoken ---
    class GPT4Tokenizer(RegexTokenizer):

        def __init__(self):
            super().__init__(pattern=GPT4_SPLIT_PATTERN)
            enc = tiktoken.get_encoding("cl100k_base")
            mergeable_ranks = enc._mergeable_ranks
            self.merges = recover_merges(mergeable_ranks)
            vocab = {idx: bytes([idx]) for idx in range(256)}
            for (p0, p1), idx in self.merges.items():
                vocab[idx] = vocab[p0] + vocab[p1]
            self.vocab = vocab
            # your code: byte_shuffle and inverse_byte_shuffle for raw bytes 0..255
            self.byte_shuffle = {i:mergeable_ranks.get(bytes([i])) for i in range(256)}
            self.inverse_byte_shuffle = {rank:i for i, rank in self.byte_shuffle.items()}
            self.register_special_tokens(GPT4_SPECIAL_TOKENS)

        def _encode_chunk(self, text_bytes):
            # your code: permute text_bytes with byte_shuffle, then run super()._encode_chunk
            # "permute"?
            # print(self.byte_shuffle)
            ids = [b for b in text_bytes] # b looped from b'text_bytes is already an int!!!
            print("Here:", ids)
            ids = [self.byte_shuffle[id] for id in ids]
            print("There:", ids)
            ids = super()._encode_chunk(ids)
            print("Where:", ids)
            return ids

        def decode(self, ids):
            # your code: join vocab bytes, then un-permute with inverse_byte_shuffle
            print("Bere:", ids)
            ids = [self.vocab[id] for id in ids] # List[bytes]
            print("Mere:", ids)
            # ids = [self.inverse_byte_shuffle[id] for id in ids]
            text_bytes = b"".join(ids) # bytes
            print("Yere:", text_bytes)
            text_bytes = [self.inverse_byte_shuffle[b] for b in text_bytes]  # bytes -for> List[int] -> List[int]
            print("Lere:", text_bytes)
            text_bytes = bytes(text_bytes) # List[int] -> bytes
            print(text_bytes)
            text = text_bytes.decode("utf-8", errors="replace")
            print("Tere:", text)
            return text


