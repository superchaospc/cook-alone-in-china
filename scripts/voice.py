#!/usr/bin/env python3
"""Generate one independently placed performance per cache entry, with a dry run by default."""
import argparse
import base64
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import urllib.request


def atomic_write(path, data):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        f.write(data)
    os.replace(f.name, path)


def generate(folder, voice, body):
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    with (folder / "lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if (folder / "ready").is_file():
            if not all((folder/name).is_file() for name in ("voice.mp3","alignment.json")):
                raise ValueError(f"Incomplete cache: {folder}")
            return
        response = folder / "response.json"
        if not response.exists():
            key = os.environ["ELEVENLABS_API_KEY"]
            receipt = folder / "submitted.json"
            if receipt.exists():
                raise SystemExit(f"Unresolved prior submission in {folder}. Reconcile generation history before resubmitting.")
            with receipt.open("xb") as f:
                f.write(body)
            url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_128"
            request = urllib.request.Request(url, data=body, headers={"Content-Type":"application/json", "xi-api-key":key})
            with urllib.request.urlopen(request, timeout=240) as r:
                atomic_write(response, r.read())
                headers = {k:v for k,v in r.headers.items() if k.lower() in ("character-cost","history-item-id","request-id")}
                atomic_write(folder/"receipt.json", json.dumps(headers).encode())
        result = json.loads(response.read_bytes())
        alignment = result.get("alignment")
        if not alignment or not alignment.get("characters"):
            raise ValueError("No alignment; inspect the saved response")
        atomic_write(folder/"voice.mp3", base64.b64decode(result["audio_base64"], validate=True))
        subprocess.run(["ffmpeg","-v","error","-xerror","-i",str(folder/"voice.mp3"),"-f","null","-"],check=True)
        atomic_write(folder/"alignment.json", json.dumps(alignment).encode())
        atomic_write(folder/"ready", b"ok\n")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("plan", type=Path, help="JSON list with one id and spoken text per cue")
    p.add_argument("cache", type=Path)
    p.add_argument("--generate", action="store_true")
    args = p.parse_args()
    voice = os.environ.get("ELEVENLABS_VOICE_ID", "")
    if not re.fullmatch(r"[A-Za-z0-9_-]+", voice):
        p.error("Set ELEVENLABS_VOICE_ID to the authorized voice")
    model = os.environ.get("ELEVEN_MODEL_ID", "eleven_v4")
    jobs = {}
    for cue in json.loads(args.plan.read_text()):
        label, text = cue["id"], cue["text"].strip()
        if not isinstance(label,str) or not label or label in jobs or not text:
            p.error("Every cue needs a unique id and nonempty spoken text")
        body = json.dumps({"model_id":model,"language_code":"en","text":text,
            "voice_settings":{"stability":0.5,"similarity_boost":0.88}},ensure_ascii=False,sort_keys=True).encode()
        digest = hashlib.sha256(voice.encode()+b"/mp3_44100_128/"+body).hexdigest()
        jobs[label] = (args.cache/digest,body)
    if not jobs:
        p.error("The cue list is empty")
    for label,(folder,body) in jobs.items():
        print(f"{label}  {'cached' if (folder/'ready').is_file() else 'uncached'}  {folder/'voice.mp3'}",flush=True)
        if args.generate:
            generate(folder,voice,body)


if __name__ == "__main__":
    main()
