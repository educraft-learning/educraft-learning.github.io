"""Experimental text-to-image baseline, not character consistency proof."""
import argparse
import hashlib
import json
import re
import time
from pathlib import Path

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("plan", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--revision", required=True)
    p.add_argument("--public-fixture", action="store_true", required=True)
    args = p.parse_args()
    if not re.fullmatch(r"[0-9a-f]{40}", args.revision):
        p.error("Verified model revision required")
    plan = json.loads(args.plan.read_text(encoding="utf-8"))
    requests = plan["requests"]
    if not 1 <= len(requests) <= 12:
        raise ValueError("Expected 1 to 12 art requests")
    for request in requests:
        if not re.fullmatch(r"scene-[0-9]{2}", request["scene_id"]):
            raise ValueError("Invalid scene ID")
    if len({r["scene_id"] for r in requests}) != len(requests):
        raise ValueError("Duplicate scene IDs")
    import torch
    import diffusers
    from diffusers import StableDiffusionXLPipeline
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA required")
    args.output.mkdir(parents=True, exist_ok=False)
    model_id = "stabilityai/stable-diffusion-xl-base-1.0"
    pipe = StableDiffusionXLPipeline.from_pretrained(model_id, revision=args.revision, torch_dtype=torch.float16)
    pipe.enable_model_cpu_offload()
    records = []
    for request in requests:
        torch.cuda.reset_peak_memory_stats()
        started = time.perf_counter()
        image = pipe(prompt=request["prompt"], generator=torch.Generator(device="cpu").manual_seed(request["seed"]), width=1024, height=1024, num_inference_steps=30).images[0]
        path = args.output / (request["scene_id"] + ".png")
        image.save(path)
        records.append({"scene_id":request["scene_id"],"seed":request["seed"],"sha256":hashlib.sha256(path.read_bytes()).hexdigest(),"seconds":time.perf_counter()-started,"peak_allocated_mb":torch.cuda.max_memory_allocated()/1024**2,"review_status":"pending"})
    report = {"model":model_id,"revision":args.revision,"gpu":torch.cuda.get_device_name(0),"torch_version":torch.__version__,"diffusers_version":diffusers.__version__,"plan_sha256":hashlib.sha256(args.plan.read_bytes()).hexdigest(),"images":records}
    (args.output/"report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")

if __name__ == "__main__":
    main()
