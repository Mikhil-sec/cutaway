"""Image-to-video and images through Magnific's API (formerly Freepik), with a hard credit cap.

The credits (about 40k) sit on the MFDC organiser's enterprise team; the user may spend them
(confirmed 2026-11-28). Magnific has no balance endpoint, so this module keeps its own ledger
(ledger_magnific.json, in credits) and stops a run before the cap:
- each task's worst-case cost is reserved BEFORE it is submitted;
- it is settled to the expected cost when a result comes back;
- it is refunded only when Magnific rejects the request outright (HTTP 4xx on submit) or reports
  the task FAILED;
- it is kept in full on a crash or timeout.

Credit costs come from magnific.com/pricing (2026-11-28), which lists the web app's costs. The API's
costs are not published, so each model has a margin until the user reads the real balance before
and after a first test call; record the real figure with `calibrate()`.

Docs: https://docs.magnific.com (base https://api.magnific.com, header x-magnific-api-key, async tasks:
POST returns data.task_id, then poll GET .../{task_id} until COMPLETED or FAILED).
Every task is logged with its prompt in generation_log.jsonl for the AI disclosure.
"""
import base64
import io
import json
import math
import os
import time
from datetime import datetime
from pathlib import Path

import httpx
from dotenv import load_dotenv
from PIL import Image

from cutaway import meta

ROOT = Path(__file__).resolve().parent.parent
API = "https://api.magnific.com"
load_dotenv(ROOT / ".env")

HARD_CAP_CREDITS = 38_000  # of about 40k: 2k of headroom for the unknown API pricing. Never raise without the user.
LEDGER = ROOT / "ledger_magnific.json"
BUDGET = min(HARD_CAP_CREDITS, int(os.environ.get("CUTAWAY_MAGNIFIC_BUDGET", HARD_CAP_CREDITS)))

# credits_per_s: from the pricing table (the web app's costs). durations: what the endpoint accepts.
# `poll`: the GET path prefix for a task. `margin` scales the reservation until a real bill confirms the cost.
MODELS = {
    # Kling 2.5 Turbo Pro 720p: 140 credits per 5 s. The image may be base64.
    "kling25_720": {"post": "/v1/ai/image-to-video/kling-v2-5-720p", "poll": "/v1/ai/image-to-video/kling-v2-5-720p",
                    "credits_per_s": 28, "durations": (5, 10), "margin": 1.5,
                    "args": lambda img, prompt, dur, end: {"image": img, "prompt": prompt, "duration": str(dur),
                                                           "negative_prompt": NEGATIVE, "cfg_scale": 0.5}},
    # Kling 3.0 Pro (1080p): 450 credits per 5 s. The docs say start_image_url is a URL; whether a data URL
    # works is untested (a 4xx on submit is refunded).
    "kling3_pro": {"post": "/v1/ai/video/kling-v3-pro", "poll": "/v1/ai/video/kling-v3",
                   "credits_per_s": 90, "durations": tuple(range(3, 16)), "margin": 1.5,
                   "args": lambda img, prompt, dur, end: {"start_image_url": img, "prompt": prompt,
                                                          "duration": str(dur), "negative_prompt": NEGATIVE,
                                                          "cfg_scale": 0.5, "generate_audio": False,
                                                          **({"end_image_url": end} if end else {})}},
    # Seedance 2.5 Pro 720p: 1760 credits per 4 s. Expensive: only for shots nothing else can do.
    "seedance25_720": {"post": "/v1/ai/video/seedance-2-5-pro-720p", "poll": "/v1/ai/video/seedance-2-5-pro-720p",
                       "credits_per_s": 440, "durations": tuple(range(4, 31)), "margin": 1.5,
                       "args": lambda img, prompt, dur, end: {"image": img, "prompt": prompt, "duration": dur,
                                                              "sound_effects": False, "no_music": True,
                                                              **({"image_end": end} if end else {})}},
}
IMAGES = {
    # Seedream 4.5: costs about 75 credits an image on the web app (the 5.0 Pro 2K price; 4.5 is not listed).
    "seedream45": {"post": "/v1/ai/text-to-image/seedream-v4-5", "poll": "/v1/ai/text-to-image/seedream-v4-5",
                   "credits": 75, "margin": 1.5},
}
NEGATIVE = "3D render, CGI, morphing, extra limbs, deformed, text, watermark, blur, low quality"


class BudgetError(RuntimeError):
    pass


def _key():
    key = os.environ.get("MAGNIFIC_API_KEY", "")
    if not key:
        raise RuntimeError("MAGNIFIC_API_KEY missing: create one at magnific.com/user/organization/api-keys "
                           "and put it in .env.")
    return key


def spent():
    if not LEDGER.exists():
        return 0.0
    return float(json.loads(LEDGER.read_text())["spent_credits"])


def _reserve(credits, force=False):
    """Add `credits` to the ledger, or refuse if that would pass the budget. Negative settles a reservation;
    force books credits already spent (an MCP call) even past the cap."""
    lock = LEDGER.with_suffix(".lock")
    for _ in range(300):
        try:
            fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            break
        except FileExistsError:
            time.sleep(0.1)
    else:
        raise RuntimeError(f"Ledger lock {lock.name} stuck; delete it if nothing else is running.")
    try:
        total = round(spent() + credits, 2)
        if credits > 0 and not force and total > BUDGET + 1e-9:
            raise BudgetError(f"Budget stop: Magnific spent {spent():.0f} credits, task needs {credits:.0f}, "
                              f"cap {BUDGET}.")
        LEDGER.write_text(json.dumps({"spent_credits": total, "updated": datetime.now().isoformat()}, indent=2))
    finally:
        os.close(fd)
        os.remove(lock)


def calibrate(real_spent_credits):
    """Raise the ledger to the real total the user read from Magnific (never lowers it)."""
    if real_spent_credits > spent():
        _reserve(real_spent_credits - spent())
    return spent()


def mcp_check(estimate_credits, balance_credits):
    """Before a paid call through the Magnific MCP (which bypasses this module): `estimate_credits` from the MCP's
    free simulate_cost, `balance_credits` from account_balance. Raises BudgetError if the call would pass the cap
    or the real balance. Calls through the MCP also need the user's OK each time (CLAUDE.md)."""
    if spent() + estimate_credits > BUDGET + 1e-9:
        raise BudgetError(f"Budget stop: {spent():.0f} spent + {estimate_credits:.0f} would pass the cap {BUDGET}.")
    if balance_credits < estimate_credits:
        raise BudgetError(f"Magnific balance {balance_credits:.0f} is below the {estimate_credits:.0f} needed.")


def mcp_record(balance_before, balance_after, model, prompt, out=None, seconds=None, estimate=None):
    """After an MCP call: book what the balance really dropped by (never less than the estimate) and log it."""
    cost = max(balance_before - balance_after, estimate or 0)
    _reserve(cost, force=True)
    meta._log(kind="video" if seconds else "image", provider="magnific-mcp", model=model, prompt=prompt,
              seconds=seconds, cost_credits=cost, estimate_credits=estimate, out=str(out) if out else None)
    return spent()


def quote(model, seconds):
    """(expected credits, worst-case reservation) for one clip."""
    m = MODELS[model]
    price = m["credits_per_s"] * math.ceil(seconds)
    return price, math.ceil(price * m["margin"])


def image_data_url(path, max_side=1920):
    """The keyframe as a JPEG data URL (the endpoints cap images at 10 MB)."""
    with Image.open(path) as im:
        im = im.convert("RGB")
        im.thumbnail((max_side, max_side), Image.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=94)
    return f"data:image/jpeg;base64,{base64.b64encode(buf.getvalue()).decode()}"


def generate(model, image, prompt, out, seconds=5, end_image=None, extra=None, timeout_s=1800):
    """Animate `image` into a clip at `out`. If <out>.pending.json exists (an earlier run died while waiting),
    collect that paid task instead of paying for a new one."""
    m = MODELS[model]
    if seconds not in m["durations"]:
        raise ValueError(f"{model} takes durations {m['durations'][0]}-{m['durations'][-1]}, not {seconds}")
    out = Path(out)
    if out.with_suffix(".pending.json").exists():
        return _run(out)
    price, reserved = quote(model, seconds)
    body = m["args"](image_data_url(image), prompt, seconds, image_data_url(end_image) if end_image else None)
    body.update(extra or {})
    return _run(out, model, m, body, price, reserved, timeout_s,
                {"prompt": prompt, "image": str(image), "seconds": seconds, "kind": "video"})


def image(model, prompt, out, extra=None, timeout_s=600):
    """Generate one image at `out` with one of IMAGES."""
    m = IMAGES[model]
    out = Path(out)
    if out.with_suffix(".pending.json").exists():
        return _run(out)
    body = {"prompt": prompt, **(extra or {})}
    return _run(out, model, m, body, m["credits"], math.ceil(m["credits"] * m["margin"]), timeout_s,
                {"prompt": prompt, "image": None, "seconds": None, "kind": "image"})


def _result_url(data):
    """The first output URL in a finished task. Images use data.generated[]; the video field is undocumented,
    so look through the whole payload."""
    gen = data.get("generated")
    if isinstance(gen, list) and gen:
        return gen[0] if isinstance(gen[0], str) else gen[0].get("url")
    stack = [data]
    while stack:
        v = stack.pop()
        if isinstance(v, str) and v.startswith("http"):
            return v
        if isinstance(v, dict):
            stack.extend(v.values())
        elif isinstance(v, list):
            stack.extend(v)
    return None


def _run(out, model=None, m=None, body=None, price=None, reserved=None, timeout_s=1800, record=None):
    pending = out.with_suffix(".pending.json")
    headers = {"x-magnific-api-key": _key()}
    if pending.exists():
        job = json.loads(pending.read_text(encoding="utf-8"))
        print(f"  resuming Magnific task {job['task_id']} for {out.name}", flush=True)
    else:
        _reserve(reserved)
        r = httpx.post(API + m["post"], json=body, headers=headers, timeout=120)
        if 400 <= r.status_code < 500:  # rejected before any work
            _reserve(-reserved)
            raise RuntimeError(f"Magnific rejected {model}: HTTP {r.status_code}: {r.text[:600]}")
        r.raise_for_status()
        task_id = r.json()["data"]["task_id"]
        job = {"task_id": task_id, "poll": f"{m['poll']}/{task_id}", "model": model, "post": m["post"],
               "price": price, "reserved": reserved, **record,
               "args": {k: ("<image>" if isinstance(v, str) and v.startswith("data:") else v) for k, v in body.items()}}
        out.parent.mkdir(parents=True, exist_ok=True)
        pending.write_text(json.dumps(job, indent=2, ensure_ascii=False), encoding="utf-8")
    with httpx.Client(headers=headers, timeout=120) as c:
        waited, errors = 0, 0
        while True:
            try:
                data = c.get(API + job["poll"]).json()["data"]
                st, errors = data.get("status"), 0
            except (httpx.HTTPError, ValueError, KeyError):
                st, data, errors = None, None, errors + 1
            if st == "COMPLETED":
                break
            if st == "FAILED":
                _reserve(-job["reserved"])
                pending.unlink()
                raise RuntimeError(f"Magnific task {job['task_id']} FAILED: {json.dumps(data)[:600]}")
            if st is not None:
                waited += 5
            if waited > timeout_s or errors > 360:
                raise TimeoutError(f"{job['model']} task {job['task_id']} still {st}; kept in {pending.name}")
            time.sleep(5)
        url = _result_url(data)
        if not url:
            raise RuntimeError(f"No output URL in task {job['task_id']}: {json.dumps(data)[:800]}")
    with httpx.stream("GET", url, timeout=600) as v:  # no API key to the CDN; links expire after 30 min
        v.raise_for_status()
        with out.open("wb") as f:
            for chunk in v.iter_bytes():
                f.write(chunk)
    _reserve(job["price"] - job["reserved"])
    meta._log(kind=job["kind"], provider="magnific", model=job["model"], endpoint=job["post"],
              request_id=job["task_id"], prompt=job["prompt"], args=job["args"], image=job["image"],
              seconds=job["seconds"], cost_credits=job["price"], out=str(out))
    pending.unlink()
    data["_prompt"] = job["prompt"]
    return data


if __name__ == "__main__":
    print(f"Magnific ledger: {spent():.0f} of {BUDGET} credits")
