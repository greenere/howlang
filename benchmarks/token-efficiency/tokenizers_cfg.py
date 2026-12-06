"""Pinned tokenizers. Each returns (token_count, [(start, end), ...]) char spans."""
import os

HF_REVISIONS = {
    "deepseek-ai/deepseek-coder-6.7b-instruct": "e5d64addd26a6a1db0f9b863abf6ee3141936807",
    "mistralai/Mistral-7B-Instruct-v0.3": "c170c708c41dac9275d15a8fff4eca08d52bab71",
}


class Tok:
    def __init__(self, name):
        self.name = name
        if name.startswith("hf:"):
            from tokenizers import Tokenizer
            repo = name[3:]
            self._hf = Tokenizer.from_pretrained(repo, revision=HF_REVISIONS[repo])
            self._tk = None
        else:
            import tiktoken
            self._tk = tiktoken.get_encoding(name)
            self._hf = None

    def spans(self, text):
        if self._tk is not None:
            ids = self._tk.encode_ordinary(text)
            _, starts = self._tk.decode_with_offsets(ids)
            ends = starts[1:] + [len(text)]
            return list(zip(starts, ends))
        enc = self._hf.encode(text, add_special_tokens=False)
        return list(enc.offsets)

    def count(self, text):
        if self._tk is not None:
            return len(self._tk.encode_ordinary(text))
        return len(self._hf.encode(text, add_special_tokens=False).ids)


def versions():
    out = {}
    try:
        import tiktoken
        out["tiktoken"] = tiktoken.__version__
    except ImportError:
        pass
    try:
        import tokenizers
        out["tokenizers"] = tokenizers.__version__
        out["hf_revisions"] = HF_REVISIONS
    except ImportError:
        pass
    return out


def load_all(names):
    return {n: Tok(n) for n in names}


os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
