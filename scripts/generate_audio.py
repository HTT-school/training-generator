import asyncio
import edge_tts
import json
import os
import hashlib
import re
from pathlib import Path

VOICES = {
    "african": "en-NG-AbeoNeural",
    "european": "en-GB-RyanNeural"
}

OUTPUT_DIR = Path("public/audio")
SCRIPT_JSON = Path("script_lines.json")
MANIFEST_PATH = Path("public/audio/manifest.json")

async def generate_voice(text, voice_key, output_path):
    voice = VOICES.get(voice_key, VOICES["european"])
    # Adjusting rate and pitch for a more professional, natural feel
    communicate = edge_tts.Communicate(text, voice, rate="+0%", pitch="+0Hz")
    await communicate.save(output_path)

async def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    if not SCRIPT_JSON.exists():
        print(f"No {SCRIPT_JSON} found. Nothing to generate.")
        return

    data = json.loads(SCRIPT_JSON.read_text())
    lines = data.get("lines", [])
    
    print(f"Found {len(lines)} narration lines in script.")
    
    manifest = {}
    if MANIFEST_PATH.exists():
        try:
            manifest = json.loads(MANIFEST_PATH.read_text())
        except:
            manifest = {}

    for item in lines:
        text = item["text"]
        vkey = item.get("voice", "african")
        content_hash = hashlib.md5((text + vkey).encode()).hexdigest()
        filename = f"{content_hash}.mp3"
        filepath = OUTPUT_DIR / filename
        
        if not filepath.exists():
            print(f"Generating: {filename} -> {text[:50]}...")
            await generate_voice(text, vkey, str(filepath))
        
        manifest[content_hash] = text

    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2))
    print("Media generation complete.")

if __name__ == "__main__":
    asyncio.run(main())
