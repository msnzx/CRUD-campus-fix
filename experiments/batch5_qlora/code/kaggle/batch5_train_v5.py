"""Batch 5 (freeze batch5-v1): QLoRA training on Kaggle. SYNTHETIC/RESEARCH-ONLY.

v5 (addendum A16): validation-scoring fix after grid attempt 1, no setting changed:
  - score_val() generated without autocast; the fp32 norm weights (prep_kbit, as in peft) make hidden states fp32
    while lm_head is fp16 -> 'expected scalar type Float but found Half'. Generation now runs under the same
    torch.autocast(cuda, compute dtype) that the Trainer uses in training. Training code is unchanged.

v4 (addendum A12): batch-size fix after pilot attempt 4, no setting changed:
  - Kaggle's T4 x2 exposes 2 GPUs; TrainingArguments.train_batch_size = per_device x n_gpu, so attempt 4 trained
    with 2 x 2 x 8 = 32 per update instead of the frozen 16. CUDA_VISIBLE_DEVICES=0 is set before torch loads, and
    make_trainer() refuses to train unless train_batch_size x gradient_accumulation_steps == 16.

v3 (addendum A10): memory fix after pilot attempt 3 (CUDA out of memory on step 1 of 10), no setting changed:
  - peft's prepare_model_for_kbit_training casts every non-4-bit fp16 weight to fp32, including the 2-D embedding
    and output matrices (2 x 151,936 x 4,096 on Qwen3-8B). prep_kbit() does the same preparation (freeze base
    weights, 1-D norm weights to fp32, activation checkpointing, input grads) but leaves those two matrices in fp16.
  - PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True (allocator setting only; no effect on the computation).

v2 (addendum A8): two implementation fixes after pilot attempt 2, no setting changed:
  - transformers 5.x removed TrainingArguments.warmup_ratio; warmup_steps=0.03 is the same rule (a float in [0,1)
    is a ratio of total steps, rounded up with math.ceil, exactly as warmup_ratio was).
  - bf16 only on GPUs with native bf16 (compute capability >= 8.0); torch reports bf16 "supported" on a T4 by
    emulation, which the design excludes (fp16 when the GPU lacks bf16).

Run in a Kaggle notebook with a GPU, the dataset folder (train_chat.jsonl, validation_chat.jsonl, DATA_MANIFEST.json)
attached, and internet on (to download Qwen3-8B and install packages).

  python batch5_train.py pilot --data DIR --revision HF_COMMIT
      Records the environment (exact library versions, pip freeze, GPU, CUDA, compute dtype, resolved model revision),
      checks the chat formatting and the loss mask on one example, checks every example fits 1024 tokens, and times
      10 optimizer steps (lr 2e-4). The pilot's weights are discarded and never used for selection.
      -> pilot/ENV_RECORD.json, pilot/PILOT_REPORT.json   (owner brings these back for the pinning addendum)

  python batch5_train.py grid --data DIR --revision HF_COMMIT
      Refuses unless pilot/ENV_RECORD.json exists and the installed versions still equal it.
      Trains the 4 frozen configurations (lr 1e-4, 2e-4 x epochs 2, 3), seed 20261121, scores each on the 45
      validation tickets with greedy decoding, and applies the frozen selection rule.
      -> runs/<config>/adapter/, runs/<config>/val_predictions.jsonl, SELECTION.json

The test set (Experiment 3 cases) is never present on Kaggle. Merging, GGUF export and scoring are separate steps.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata as md
import json
import os
import platform
import re
import subprocess
import sys
import time
from pathlib import Path

os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")  # v3: before torch loads
os.environ["CUDA_VISIBLE_DEVICES"] = "0"                                    # v4: one GPU, so n_gpu == 1

SEED = 20261121
BASE = "Qwen/Qwen3-8B"
LORA = dict(r=16, lora_alpha=32, lora_dropout=0.05, bias="none", task_type="CAUSAL_LM",
            target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"])
PER_DEVICE_BATCH, GRAD_ACCUM = 2, 8          # effective batch 16
MAX_LEN = 1024
WARMUP_RATIO, MAX_GRAD_NORM = 0.03, 1.0
GRID = [(1e-4, 2), (1e-4, 3), (2e-4, 2), (2e-4, 3)]
PILOT_STEPS = 10
PACKAGES = ["torch", "transformers", "peft", "trl", "bitsandbytes", "datasets", "accelerate", "huggingface_hub",
            "safetensors", "tokenizers"]
JSON_RE = re.compile(r"\{.*\}", re.S)        # identical to production / Experiment 3 parsing


def sha_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def load_data(data: Path):
    man = json.loads((data / "DATA_MANIFEST.json").read_text(encoding="utf-8"))
    for name, h in man["files"].items():
        if sha_file(data / name) != h:
            sys.exit(f"REFUSED: {name} does not match DATA_MANIFEST.json")
    rd = lambda n: [json.loads(l) for l in (data / n).read_text(encoding="utf-8").splitlines() if l.strip()]
    train, val = rd("train_chat.jsonl"), rd("validation_chat.jsonl")
    assert len(train) == man["counts"]["train"] and len(val) == man["counts"]["validation"]
    return man, train, val


def versions() -> dict:
    out = {}
    for p in PACKAGES:
        try:
            out[p] = md.version(p)
        except md.PackageNotFoundError:
            out[p] = None
    return out


def compute_dtype():
    import torch
    return torch.bfloat16 if torch.cuda.get_device_capability(0)[0] >= 8 else torch.float16


def render(tok, ex) -> tuple[str, str]:
    """Prompt with Qwen3's template, thinking disabled (matches Ollama think:false); completion = target JSON."""
    prompt = tok.apply_chat_template(ex["messages"][:2], tokenize=False, add_generation_prompt=True,
                                     enable_thinking=False)
    return prompt, ex["messages"][2]["content"]


def load_model(revision: str):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
    tok = AutoTokenizer.from_pretrained(BASE, revision=revision)
    bnb = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_use_double_quant=True,
                             bnb_4bit_compute_dtype=compute_dtype())
    model = AutoModelForCausalLM.from_pretrained(BASE, revision=revision, quantization_config=bnb,
                                                 device_map={"": 0}, torch_dtype=compute_dtype())
    model.config.use_cache = False
    return tok, model


def prep_kbit(model):
    """peft prepare_model_for_kbit_training (0.22.0) without upcasting the 2-D embedding/output matrices to fp32."""
    import torch
    for p in model.parameters():
        p.requires_grad = False
        if p.ndim == 1 and p.dtype in (torch.float16, torch.bfloat16):
            p.data = p.data.to(torch.float32)          # norm weights in fp32, as peft does
    torch.cuda.empty_cache()
    model.activation_checkpointing_enable(activation_checkpointing_kwargs={"use_reentrant": False})
    model.enable_input_require_grads()
    return model


def make_trainer(tok, model, train, lr, epochs, out_dir, max_steps=-1):
    import torch
    from datasets import Dataset
    from peft import LoraConfig, get_peft_model
    from transformers import Trainer, TrainingArguments, set_seed
    set_seed(SEED)
    model = prep_kbit(model)
    model = get_peft_model(model, LoraConfig(**LORA))
    eos = tok.convert_tokens_to_ids("<|im_end|>")

    def encode(ex):
        prompt, target = render(tok, ex)
        p_ids = tok(prompt, add_special_tokens=False)["input_ids"]
        c_ids = tok(target, add_special_tokens=False)["input_ids"] + [eos]
        ids = p_ids + c_ids
        if len(ids) > MAX_LEN:
            raise SystemExit(f"REFUSED: {ex['ticket_id']} has {len(ids)} tokens > {MAX_LEN} (no truncation allowed)")
        return {"input_ids": ids, "attention_mask": [1] * len(ids), "labels": [-100] * len(p_ids) + c_ids}

    ds = Dataset.from_list([encode(ex) for ex in train])

    def collate(batch):
        n = max(len(b["input_ids"]) for b in batch)
        pad = tok.pad_token_id if tok.pad_token_id is not None else eos
        f = lambda k, v: torch.tensor([b[k] + [v] * (n - len(b[k])) for b in batch])
        return {"input_ids": f("input_ids", pad), "attention_mask": f("attention_mask", 0), "labels": f("labels", -100)}

    bf16 = compute_dtype() == torch.bfloat16
    args = TrainingArguments(
        output_dir=str(out_dir), per_device_train_batch_size=PER_DEVICE_BATCH, gradient_accumulation_steps=GRAD_ACCUM,
        learning_rate=lr, num_train_epochs=epochs, max_steps=max_steps, lr_scheduler_type="cosine",
        warmup_steps=WARMUP_RATIO, max_grad_norm=MAX_GRAD_NORM, weight_decay=0.0, optim="paged_adamw_8bit",
        bf16=bf16, fp16=not bf16, gradient_checkpointing=True, logging_steps=1, save_strategy="no",
        report_to="none", seed=SEED, data_seed=SEED, remove_unused_columns=False)
    eff = args.train_batch_size * args.gradient_accumulation_steps
    if args.n_gpu != 1 or eff != PER_DEVICE_BATCH * GRAD_ACCUM or eff != 16:
        raise SystemExit(f"REFUSED: effective batch {eff} (n_gpu {args.n_gpu}); frozen value is 16")
    return Trainer(model=model, args=args, train_dataset=ds, data_collator=collate), ds


def env_record(revision: str) -> dict:
    import torch
    from huggingface_hub import model_info
    try:
        smi = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader"],
                             capture_output=True, text=True, timeout=30).stdout.strip()
    except Exception as e:  # noqa: BLE001
        smi = f"unavailable: {e}"
    freeze = subprocess.run([sys.executable, "-m", "pip", "freeze"], capture_output=True, text=True).stdout
    return {"python": sys.version, "platform": platform.platform(), "versions": versions(),
            "pip_freeze_sha256": hashlib.sha256(freeze.encode()).hexdigest(), "pip_freeze": freeze.splitlines(),
            "cuda": torch.version.cuda, "gpu": smi, "gpu_count": torch.cuda.device_count(),
            "compute_dtype": str(compute_dtype()), "base_model": BASE, "revision_requested": revision,
            "revision_resolved": model_info(BASE, revision=revision).sha,
            "kaggle_image": os.environ.get("KAGGLE_DOCKER_IMAGE") or os.environ.get("KAGGLE_KERNEL_RUN_TYPE")}


def pilot(a) -> None:
    out = Path(a.out) / "pilot"
    out.mkdir(parents=True, exist_ok=False)
    man, train, val = load_data(Path(a.data))
    env = env_record(a.revision)
    (out / "ENV_RECORD.json").write_text(json.dumps(env, indent=1), encoding="utf-8")
    tok, model = load_model(a.revision)
    prompt, target = render(tok, train[0])
    lens = [len(tok(render(tok, ex)[0] + ex["messages"][2]["content"], add_special_tokens=False)["input_ids"]) + 1
            for ex in train + val]
    trainer, ds = make_trainer(tok, model, train, 2e-4, 1, out / "tmp", max_steps=PILOT_STEPS)
    ex0 = ds[0]
    supervised = tok.decode([t for t, l in zip(ex0["input_ids"], ex0["labels"]) if l != -100])
    t0 = time.time()
    trainer.train()
    secs = time.time() - t0
    import torch
    rep = {"data_manifest": man, "prompt_tail_repr": repr(prompt[-120:]), "supervised_text": supervised,
           "mask_ok": supervised == target + "<|im_end|>", "thinking_block_in_prompt": "<think>" in prompt,
           "max_tokens": max(lens), "fits_1024": max(lens) <= MAX_LEN, "pilot_steps": PILOT_STEPS,
           "seconds_for_pilot_steps": round(secs, 1), "seconds_per_optimizer_step": round(secs / PILOT_STEPS, 2),
           "steps_per_epoch": -(-len(train) // (PER_DEVICE_BATCH * GRAD_ACCUM)),
           "peak_gpu_mem_gb": round(torch.cuda.max_memory_allocated() / 1e9, 2),
           "note": "Pilot weights discarded. Use only to pin versions and estimate GPU time."}
    rep["estimated_grid_hours"] = round(rep["seconds_per_optimizer_step"] * rep["steps_per_epoch"]
                                        * sum(e for _, e in GRID) / 3600, 2)
    (out / "PILOT_REPORT.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print(json.dumps({k: rep[k] for k in ("mask_ok", "fits_1024", "max_tokens", "seconds_per_optimizer_step",
                                         "estimated_grid_hours", "peak_gpu_mem_gb")}, indent=1))
    if not (rep["mask_ok"] and rep["fits_1024"]):
        sys.exit("PILOT FAILED a check; do not run the grid")


def parse(text: str):
    m = JSON_RE.search(text.strip())
    if not m:
        return None, None
    try:
        obj = json.loads(m.group(0))
    except json.JSONDecodeError:
        return None, None
    return str(obj.get("issue_type", "")).strip(), str(obj.get("priority", "")).strip()


def score_val(tok, model, val) -> dict:
    import torch
    model.eval()
    model.config.use_cache = True
    preds = []
    for ex in val:
        prompt, _ = render(tok, ex)
        ids = tok(prompt, return_tensors="pt", add_special_tokens=False).to(model.device)
        with torch.no_grad(), torch.autocast(device_type="cuda", dtype=compute_dtype()):
            out = model.generate(**ids, max_new_tokens=64, do_sample=False)
        text = tok.decode(out[0][ids["input_ids"].shape[1]:], skip_special_tokens=True)
        it, pr = parse(text)
        preds.append({"ticket_id": ex["ticket_id"], "raw": text, "issue_type": it, "priority": pr,
                      "gold_issue_type": ex["gold_issue_type"], "gold_priority": ex["gold_priority"]})
    n = len(preds)
    urgent = [p for p in preds if p["gold_priority"] == "URGENT"]
    return {"preds": preds,
            "priority_acc": sum(p["priority"] == p["gold_priority"] for p in preds) / n,
            "urgent_recall": sum(p["priority"] == "URGENT" for p in urgent) / len(urgent),
            "issue_type_acc": sum(p["issue_type"] == p["gold_issue_type"] for p in preds) / n,
            "parse_failures": sum(p["priority"] is None for p in preds)}


def grid(a) -> None:
    root = Path(a.out)
    env = json.loads((root / "pilot" / "ENV_RECORD.json").read_text(encoding="utf-8"))
    if versions() != env["versions"]:
        sys.exit(f"REFUSED: installed versions differ from the pilot record: {versions()} vs {env['versions']}")
    if a.revision != env["revision_resolved"]:
        sys.exit(f"REFUSED: --revision must be the exact commit the pilot resolved: {env['revision_resolved']}")
    import gc
    import torch
    man, train, val = load_data(Path(a.data))
    results = []
    for lr, ep in GRID:
        name = f"lr{lr:g}_ep{ep}"
        d = root / "runs" / name
        if (d / "result.json").exists():
            results.append(json.loads((d / "result.json").read_text(encoding="utf-8")))
            continue
        d.mkdir(parents=True, exist_ok=True)
        tok, model = load_model(a.revision)
        trainer, _ = make_trainer(tok, model, train, lr, ep, d / "tmp")
        t0 = time.time()
        trainer.train()
        secs = time.time() - t0
        trainer.model.save_pretrained(d / "adapter")
        sc = score_val(tok, trainer.model, val)
        (d / "val_predictions.jsonl").write_text("".join(json.dumps(p) + "\n" for p in sc.pop("preds")),
                                                encoding="utf-8")
        res = {"config": name, "lr": lr, "epochs": ep, "train_seconds": round(secs, 1), **sc,
               "adapter_sha256": sha_file(d / "adapter" / "adapter_model.safetensors")}
        (d / "result.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
        results.append(res)
        del trainer, model
        gc.collect()
        torch.cuda.empty_cache()
    # frozen rule: highest validation priority accuracy; ties -> higher urgent recall, lower lr, fewer epochs
    best = sorted(results, key=lambda r: (-r["priority_acc"], -r["urgent_recall"], r["lr"], r["epochs"]))[0]
    sel = {"freeze": "batch5-v1", "rule": "max validation priority accuracy; ties: urgent recall, lower lr, fewer epochs",
           "results": results, "selected": best["config"], "data_manifest": man, "revision": a.revision}
    (root / "SELECTION.json").write_text(json.dumps(sel, indent=1), encoding="utf-8")
    print(json.dumps({r["config"]: (round(r["priority_acc"], 3), round(r["urgent_recall"], 3)) for r in results}),
          "selected:", best["config"])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["pilot", "grid"])
    ap.add_argument("--data", required=True)
    ap.add_argument("--revision", required=True, help="exact Hugging Face commit of Qwen/Qwen3-8B")
    ap.add_argument("--out", default="/kaggle/working/batch5")
    a = ap.parse_args()
    (pilot if a.mode == "pilot" else grid)(a)


if __name__ == "__main__":
    main()
