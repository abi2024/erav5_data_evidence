"""
Step 1: Gemma 4 spec and tokenizer
==================================

Downloads the real config.json for Gemma 4 31B (and Gemma 3 27B for the
delta), extracts the fields that matter for a vocab-size decision, computes
the embedding + output-head parameter cost from the ACTUAL hidden size and
tie_word_embeddings flag, and smoke-tests the tokenizer on a few languages.

Everything is saved to gemma_spec_output/ -- nothing is print-only.

Why this matters for the assignment:
  - embedding cost = vocab_size x hidden_size  (x2 if embeddings are UNtied)
  - Gemma has historically TIED embeddings, which halves the cost.
    Whether Gemma 4 ties is not stated anywhere secondary -- the config is
    the only authority. This flag doubles or halves your vocab-cost argument.

Requirements:
    pip install -U transformers huggingface_hub
    (Gemma 4 needs a recent transformers; the script reports your version
     and fails with a clear message if it is too old.)

Usage:
    python gemma_spec.py
"""

import json
from pathlib import Path

from huggingface_hub import hf_hub_download

OUT = Path("gemma_spec_output")
OUT.mkdir(exist_ok=True)

# First repo that works is used. Gemma 4 pretrained repos have no -pt suffix.
CANDIDATE_REPOS = {
    "gemma-4-31b": ["google/gemma-4-31B", "google/gemma-4-31B-it"],
    "gemma-3-27b": ["google/gemma-3-27b-pt", "google/gemma-3-27b-it"],
}

# Config fields worth recording (pulled from text_config if nested).
FIELDS = [
    "model_type", "vocab_size", "hidden_size", "intermediate_size",
    "num_hidden_layers", "num_attention_heads", "num_key_value_heads",
    "head_dim", "global_head_dim", "sliding_window",
    "max_position_embeddings", "rope_theta", "tie_word_embeddings",
]

# Smoke-test texts: one line each, chosen to hit different script regimes.
SMOKE_TEXTS = {
    "english":        "The quick brown fox jumps over the lazy dog near the river bank.",
    "hindi_deva":     "भारत एक विशाल देश है जहाँ अनेक भाषाएँ बोली जाती हैं।",
    "hindi_roman":    "Bharat ek vishal desh hai jahan anek bhashayen boli jaati hain.",
    "odia":           "ଭାରତ ଏକ ବିଶାଳ ଦେଶ ଯେଉଁଠାରେ ଅନେକ ଭାଷା କୁହାଯାଏ।",
    "telugu":         "భారతదేశం అనేక భాషలు మాట్లాడే విశాలమైన దేశం.",
    "python_code":    "def fib(n):\n    return n if n < 2 else fib(n-1) + fib(n-2)",
}


def fetch_config(label, repos):
    """Download config.json from the first candidate repo that works."""
    for repo in repos:
        try:
            path = hf_hub_download(repo, "config.json", repo_type="model")
            cfg = json.loads(Path(path).read_text())
            print(f"[{label}] config from {repo}")
            return repo, cfg
        except Exception as exc:
            print(f"[{label}] {repo}: {type(exc).__name__}: {str(exc)[:90]}")
    return None, None


def extract(cfg):
    """Pull the fields we care about; look inside text_config if nested."""
    text = cfg.get("text_config", cfg)
    out = {}
    for f in FIELDS:
        # tie_word_embeddings sometimes sits at top level, sometimes nested.
        out[f] = text.get(f, cfg.get(f))
    return out


def embedding_cost(spec, target_params=40e9):
    """
    Parameter cost of the embedding table and output head, from the actual
    config -- not an assumed hidden size, not an assumed tie flag.
    """
    vocab, hidden = spec.get("vocab_size"), spec.get("hidden_size")
    tied = spec.get("tie_word_embeddings")
    if not (vocab and hidden):
        return {"note": "vocab_size or hidden_size missing from config"}

    embed = vocab * hidden                      # input embedding table
    head = 0 if tied else vocab * hidden        # output head, free if tied
    total = embed + head
    return {
        "vocab_size": vocab,
        "hidden_size": hidden,
        "tie_word_embeddings": tied,
        "embedding_params": embed,
        "output_head_params": head,
        "total_params": total,
        "total_params_B": round(total / 1e9, 3),
        "pct_of_40B_target": round(100 * total / target_params, 2),
        "note": ("tied: output head shares the embedding weights, so the "
                 "cost is vocab x hidden ONCE" if tied else
                 "untied: embedding and head are separate, cost is 2 x vocab x hidden"),
    }


def smoke_test_tokenizer(repos):
    """Load the tokenizer and tokenize each smoke text. Returns dict."""
    import transformers
    from transformers import AutoTokenizer

    result = {"transformers_version": transformers.__version__}
    tok, used = None, None
    for repo in repos:
        try:
            tok = AutoTokenizer.from_pretrained(repo)
            used = repo
            break
        except Exception as exc:
            result[f"load_error_{repo}"] = f"{type(exc).__name__}: {str(exc)[:120]}"

    if tok is None:
        result["status"] = ("FAILED -- if the error mentions an unknown model "
                            "type, upgrade transformers: pip install -U transformers")
        return result

    result["status"] = "ok"
    result["repo"] = used
    result["tokenizer_vocab_size"] = len(tok)
    result["special_tokens"] = {k: str(v) for k, v in tok.special_tokens_map.items()}

    samples = {}
    for name, text in SMOKE_TEXTS.items():
        ids = tok.encode(text, add_special_tokens=False)
        words = len(text.split())
        samples[name] = {
            "words": words,
            "tokens": len(ids),
            "tokens_per_word": round(len(ids) / words, 2),
        }
    result["samples"] = samples
    return result


def main():
    summary = {}

    # --- configs -----------------------------------------------------------
    for label, repos in CANDIDATE_REPOS.items():
        repo, cfg = fetch_config(label, repos)
        if cfg is None:
            summary[label] = {"status": "config unavailable"}
            continue
        (OUT / f"{label}_config_raw.json").write_text(json.dumps(cfg, indent=2))
        spec = extract(cfg)
        spec["repo"] = repo
        spec["embedding_cost"] = embedding_cost(spec)
        summary[label] = spec

    # --- tokenizer smoke test (Gemma 4 only; step 2 does the full bench) ---
    print("\nsmoke-testing Gemma 4 tokenizer")
    summary["gemma4_tokenizer_smoke_test"] = smoke_test_tokenizer(
        CANDIDATE_REPOS["gemma-4-31b"])

    # --- save --------------------------------------------------------------
    out_path = OUT / "summary.json"
    out_path.write_text(json.dumps(summary, indent=2))
    print(f"\nwrote {out_path}")

    # Console recap of the two decision-relevant numbers.
    for label in CANDIDATE_REPOS:
        s = summary.get(label, {})
        ec = s.get("embedding_cost", {})
        if "total_params_B" in ec:
            print(f"  {label}: hidden={s.get('hidden_size')}  "
                  f"tied={s.get('tie_word_embeddings')}  "
                  f"embed+head={ec['total_params_B']}B  "
                  f"({ec['pct_of_40B_target']}% of a 40B model)")


if __name__ == "__main__":
    main()