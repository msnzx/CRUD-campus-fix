"""Batch 5 (freeze batch5-v1): build the scoring GGUFs on Kaggle (CPU). SYNTHETIC/RESEARCH-ONLY.

Identical pipeline for both arms (fair-comparison rule of the design), differing only in the LoRA merge:

  base   : Qwen/Qwen3-8B @ REVISION, loaded in bf16 -> save_pretrained -> convert_hf_to_gguf (bf16) -> Q4_K_M  (= B0)
  merged : same, with the selected LoRA adapter merged (merge_and_unload) before save_pretrained          (= FT)

llama.cpp is cloned at a pinned commit; only llama-quantize is built (CPU). No GPU is needed and no model is run
(no generation). Output: /kaggle/working/export/<name>.gguf + EXPORT_RECORD.json. The test set is never present.

  python batch5_export.py base   --name campusfix-b5-b0
  python batch5_export.py merged --name campusfix-b5-ft --adapter DIR --adapter-sha256 HEX
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata as md
import json
import os
import platform
import shutil
import subprocess
import sys
import time
from pathlib import Path

BASE = "Qwen/Qwen3-8B"
REVISION = "b968826d9c46dd6066d109eabc6255188de91218"      # pinned in addendum A14
LLAMA_REPO = "https://github.com/ggml-org/llama.cpp.git"
LLAMA_TAG = "b12627"
LLAMA_COMMIT = "225a5345bbb0e0c70859af5441ba922beb666fcf"    # pinned in addendum A17
QUANT = "Q4_K_M"                                             # D3
WORK = Path("/tmp/b5export")
OUT = Path("/kaggle/working/export")


def sh(cmd, **kw):
    print("+", " ".join(map(str, cmd)), flush=True)
    subprocess.run(cmd, check=True, **kw)


def sha_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 24), b""):
            h.update(chunk)
    return h.hexdigest()


def ver(p):
    try:
        return md.version(p)
    except md.PackageNotFoundError:
        return None


def llama_cpp() -> Path:
    src = WORK / "llama.cpp"
    sh(["git", "clone", "--quiet", LLAMA_REPO, str(src)])
    sh(["git", "-C", str(src), "checkout", "--quiet", LLAMA_COMMIT])
    head = subprocess.run(["git", "-C", str(src), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    if head != LLAMA_COMMIT:
        sys.exit(f"REFUSED: llama.cpp HEAD {head} != pinned {LLAMA_COMMIT}")
    sh([sys.executable, "-m", "pip", "install", "-q", str(src / "gguf-py"), "sentencepiece", "protobuf"])
    sh(["cmake", "-S", str(src), "-B", str(src / "build"), "-DGGML_CUDA=OFF", "-DLLAMA_CURL=OFF",
        "-DCMAKE_BUILD_TYPE=Release"])
    sh(["cmake", "--build", str(src / "build"), "--target", "llama-quantize", "-j", str(os.cpu_count() or 2)])
    return src


def build_hf(mode: str, adapter: Path | None, adapter_sha: str | None) -> Path:
    import torch
    from huggingface_hub import model_info
    from transformers import AutoModelForCausalLM, AutoTokenizer
    resolved = model_info(BASE, revision=REVISION).sha
    if resolved != REVISION:
        sys.exit(f"REFUSED: model revision resolved to {resolved}")
    tok = AutoTokenizer.from_pretrained(BASE, revision=REVISION)
    model = AutoModelForCausalLM.from_pretrained(BASE, revision=REVISION, dtype=torch.bfloat16,
                                                 low_cpu_mem_usage=True, device_map={"": "cpu"})
    if mode == "merged":
        if sha_file(adapter / "adapter_model.safetensors") != adapter_sha:
            sys.exit("REFUSED: adapter hash differs from the selection record")
        from peft import PeftModel
        model = PeftModel.from_pretrained(model, str(adapter)).merge_and_unload()
    hf_cache = Path(os.environ.get("HF_HOME", Path.home() / ".cache" / "huggingface"))
    out = WORK / "hf"
    model.save_pretrained(out, safe_serialization=True)
    tok.save_pretrained(out)
    del model
    shutil.rmtree(hf_cache / "hub", ignore_errors=True)          # free disk: weights now live in `out`
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["base", "merged"])
    ap.add_argument("--name", required=True)
    ap.add_argument("--adapter")
    ap.add_argument("--adapter-sha256")
    a = ap.parse_args()
    if a.mode == "merged" and not (a.adapter and a.adapter_sha256):
        sys.exit("merged mode needs --adapter and --adapter-sha256")
    WORK.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=False)
    t0 = time.time()
    src = llama_cpp()
    hf = build_hf(a.mode, Path(a.adapter) if a.adapter else None, a.adapter_sha256)
    bf16 = WORK / f"{a.name}-bf16.gguf"
    sh([sys.executable, str(src / "convert_hf_to_gguf.py"), str(hf), "--outtype", "bf16", "--outfile", str(bf16)])
    shutil.rmtree(hf)
    final = OUT / f"{a.name}-{QUANT.lower()}.gguf"
    sh([str(src / "build" / "bin" / "llama-quantize"), str(bf16), str(final), QUANT])
    bf16.unlink()
    rec = {"freeze": "batch5-v1", "mode": a.mode, "name": a.name, "base_model": BASE, "revision": REVISION,
           "adapter_sha256": a.adapter_sha256, "llama_cpp_tag": LLAMA_TAG, "llama_cpp_commit": LLAMA_COMMIT,
           "quant": QUANT, "pipeline": "bf16 load -> (merge) -> save_pretrained -> convert_hf_to_gguf bf16 -> quantize",
           "gguf": final.name, "gguf_sha256": sha_file(final), "gguf_bytes": final.stat().st_size,
           "seconds": round(time.time() - t0, 1), "python": sys.version, "platform": platform.platform(),
           "versions": {p: ver(p) for p in ("torch", "transformers", "peft", "huggingface_hub", "safetensors",
                                            "gguf", "numpy", "sentencepiece")},
           "kaggle_image": os.environ.get("KAGGLE_DOCKER_IMAGE")}
    (OUT / "EXPORT_RECORD.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
    print(json.dumps(rec, indent=1))


if __name__ == "__main__":
    main()
