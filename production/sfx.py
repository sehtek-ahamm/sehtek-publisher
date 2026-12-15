"""Generate sound effects with the ElevenLabs Sound Effects API.

Usage: python production/sfx.py production/sfx/<name>.json review-sfx/<name>
Spec: {"effects": [{"name": "baby-cry", "prompt": "...", "seconds": 3}]}
"""
import json, sys
from pathlib import Path
import requests
sys.path.insert(0, str(Path(__file__).resolve().parent))
import services

spec = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
key = services._key("ELEVENLABS_API_KEY")
for fx in spec["effects"]:
    r = requests.post("https://api.elevenlabs.io/v1/sound-generation",
                      headers={"xi-api-key": key, "Content-Type": "application/json"},
                      json={"text": fx["prompt"], "duration_seconds": fx.get("seconds", 3), "prompt_influence": 0.5},
                      timeout=120)
    if r.status_code != 200:
        print(f"  {fx['name']}: FAILED {r.status_code} {r.text[:200]}"); continue
    (out / f"{fx['name']}.mp3").write_bytes(r.content)
    print(f"  {fx['name']}: ok")
