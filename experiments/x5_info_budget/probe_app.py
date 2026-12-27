"""Throwaway probe: checks library APIs and network access used by app.py (CPU only, cheap).

PYTHONPATH=. .venv/bin/modal run experiments/x5_info_budget/probe_app.py
"""

import modal

from cloud.common import CPU_S, VOL, app_tags, image, vol

app = modal.App("sd-x5-probe", tags=app_tags("x5"))


@app.function(image=image, volumes={VOL: vol}, **CPU_S)
def probe() -> str:
    import traceback
    out = {}
    try:
        _probe(out)
    except Exception:  # noqa: BLE001
        out["ERROR"] = traceback.format_exc()
    import json
    return json.dumps(out, default=repr, indent=1)


def _probe(out: dict) -> None:
    import io
    import zipfile

    import requests
    import torch
    import transformers
    from transformers import AutoModelForCausalLM, AutoTokenizer, DynamicCache

    out.update({"transformers": transformers.__version__, "torch": torch.__version__})
    out["dyncache_attrs"] = [a for a in dir(DynamicCache) if not a.startswith("_")][:60]

    # network: AAC corpus readme + DailyDialog parquet head
    r = requests.get("http://www.aactext.org/imagine/aac_comm.zip", timeout=60)
    out["aac_status"] = r.status_code
    if r.ok:
        z = zipfile.ZipFile(io.BytesIO(r.content))
        out["aac_files"] = z.namelist()[:40]
        for n in z.namelist():
            if n.endswith("sent_test_aac.txt"):
                out["aac_test_head"] = z.read(n).decode("utf-8", "replace").splitlines()[:12]
            if n.endswith("readme.txt"):
                out["aac_readme"] = z.read(n).decode("utf-8", "replace")[:1500]

    mid = "HuggingFaceTB/SmolLM2-135M"
    tok = AutoTokenizer.from_pretrained(mid)
    model = AutoModelForCausalLM.from_pretrained(mid, dtype=torch.float32)
    model.eval()
    s = "B: How are you?\nA: I'm fine, thanks. Let's meet at 5pm near the well-known café."
    enc = tok(s, return_offsets_mapping=True)
    out["offsets_ok"] = True
    out["tokens"] = [(tok.convert_ids_to_tokens(i), o) for i, o in zip(enc["input_ids"], enc["offset_mapping"])][:40]
    out["bos"] = (tok.bos_token, tok.eos_token, tok.bos_token_id, tok.eos_token_id)
    ids = torch.tensor([enc["input_ids"]])
    with torch.no_grad():
        o = model(input_ids=ids, use_cache=True)
    out["output_keys"] = list(o.keys())
    cache = getattr(o, "past_key_values", None)
    if cache is None:
        cache = getattr(o, "cache", None)
    out["cache_type"] = type(cache).__name__
    out["cache_has_layers"] = hasattr(cache, "layers")
    out["cache_has_key_cache"] = hasattr(cache, "key_cache")
    if hasattr(cache, "layers"):
        L0 = cache.layers[0]
        out["layer_attrs"] = [a for a in dir(L0) if not a.startswith("_")][:40]
        k0 = L0.keys
    else:
        k0 = cache.key_cache[0]
    out["k_shape"] = list(k0.shape)

    # build an expanded cache for prefix t and compare logits with full recomputation
    t = 10
    B = 3
    kv = [(l.keys, l.values) for l in cache.layers] if hasattr(cache, "layers") else list(zip(cache.key_cache, cache.value_cache))
    try:
        c2 = DynamicCache(config=model.config)
        out["dyn_with_config"] = True
    except Exception as e:  # noqa: BLE001
        out["dyn_with_config"] = repr(e)
        c2 = DynamicCache()
    for li, (k, v) in enumerate(kv):
        c2.update(k[:, :, :t].expand(B, -1, -1, -1).contiguous(), v[:, :, :t].expand(B, -1, -1, -1).contiguous(), li)
    new = torch.tensor([[enc["input_ids"][t]], [enc["input_ids"][t]], [enc["input_ids"][t]]])
    import inspect
    out["forward_params"] = [k for k in inspect.signature(model.forward).parameters][:30]
    kwname = "cache" if "cache" in inspect.signature(model.forward).parameters else "past_key_values"
    out["kwname"] = kwname
    with torch.no_grad():
        o2 = model(input_ids=new, use_cache=False, **{kwname: c2})
    ref = o.logits[0, t]
    out["max_abs_diff_expand"] = float((o2.logits[:, -1] - ref).abs().max())
    # two-token continuation
    c3 = DynamicCache()
    for li, (k, v) in enumerate(kv):
        c3.update(k[:, :, :t].expand(2, -1, -1, -1).contiguous(), v[:, :, :t].expand(2, -1, -1, -1).contiguous(), li)
    new2 = torch.tensor([enc["input_ids"][t : t + 2]] * 2)
    with torch.no_grad():
        o3 = model(input_ids=new2, use_cache=False, **{kwname: c3})
    out["max_abs_diff_2tok"] = float((o3.logits[:, -1] - o.logits[0, t + 1]).abs().max())

    qt = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-0.5B")
    e2 = qt(s, return_offsets_mapping=True)
    out["qwen_tokens"] = [(qt.convert_ids_to_tokens(i), o) for i, o in zip(e2["input_ids"], e2["offset_mapping"])][:40]
    out["qwen_bos_eos"] = (qt.bos_token, qt.eos_token, qt.bos_token_id, qt.eos_token_id)
    out["qwen_vocab"] = len(qt)

    import cmudict

    d = cmudict.dict()
    out["cmu_n"] = len(d)
    out["cmu_examples"] = {w: d.get(w) for w in ["undo", "spell", "hello", "the", "café", "pizza"]}
    vol.commit()


@app.local_entrypoint()
def main():
    import json

    print(probe.remote())
