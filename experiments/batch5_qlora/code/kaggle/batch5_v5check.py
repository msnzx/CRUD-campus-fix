"""Batch 5 (freeze batch5-v1): v5 GPU check (addendum A20). SYNTHETIC/RESEARCH-ONLY.

Imports the UNCHANGED, hash-checked batch5_train.py (v5, fb529ab0...) and calls its own functions:
  load_model -> make_trainer(lr 1e-4, max_steps=2) -> trainer.train() -> score_val() on all 45 validation tickets.
Purpose: prove the training -> validation-generation path runs end to end before the 2-2.5 h grid.
Weights are discarded (no adapter saved). Validation numbers are a crash check only: never reported, never used.

  python batch5_v5check.py --train-script /kaggle/working/batch5_train.py --data DIR --revision HF_COMMIT --env ENV_RECORD.json
"""
import argparse
import hashlib
import importlib.util
import json
import sys
import time
from pathlib import Path

V5_SHA = "fb529ab0556ef248e6415e956691c13830e84a463b6b6c9837170b99a16a5e79"
CHECK_STEPS = 2

ap = argparse.ArgumentParser()
ap.add_argument("--train-script", required=True)
ap.add_argument("--data", required=True)
ap.add_argument("--revision", required=True)
ap.add_argument("--env", required=True)
a = ap.parse_args()

src = Path(a.train_script)
if hashlib.sha256(src.read_bytes()).hexdigest() != V5_SHA:
    sys.exit("REFUSED: training script is not v5")
spec = importlib.util.spec_from_file_location("batch5_train", src)
b5 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b5)          # sets CUDA_VISIBLE_DEVICES=0 before torch loads, as in the grid

env = json.loads(Path(a.env).read_text(encoding="utf-8"))
if b5.versions() != env["versions"]:
    sys.exit(f"REFUSED: installed versions differ from the pilot record: {b5.versions()} vs {env['versions']}")
if a.revision != env["revision_resolved"]:
    sys.exit("REFUSED: --revision is not the pinned commit")

import torch  # noqa: E402

man, train, val = b5.load_data(Path(a.data))
tok, model = b5.load_model(a.revision)
trainer, _ = b5.make_trainer(tok, model, train, 1e-4, 2, Path("/kaggle/working/v5check_tmp"), max_steps=CHECK_STEPS)
t0 = time.time()
trainer.train()
train_s = time.time() - t0
t1 = time.time()
sc = b5.score_val(tok, trainer.model, val)          # the exact v5 function that crashed in grid attempt 1
gen_s = time.time() - t1
rep = {"check": "v5 GPU check, addendum A20", "steps_done": trainer.state.global_step,
       "train_seconds": round(train_s, 1), "val_generated": len(sc["preds"]), "val_expected": len(val),
       "generation_seconds": round(gen_s, 1), "compute_dtype": str(b5.compute_dtype()),
       "gpu_count_visible": torch.cuda.device_count(),
       "peak_gpu_mem_gb": round(torch.cuda.max_memory_allocated() / 1e9, 2)}
rep["pass"] = rep["steps_done"] == CHECK_STEPS and rep["val_generated"] == rep["val_expected"]
Path("/kaggle/working/V5CHECK_REPORT.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
print("V5CHECK", json.dumps(rep), flush=True)
sys.exit(0 if rep["pass"] else 1)
