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
DATA_DIR = Path("src/data")
MANIFEST_PATH = Path("public/audio/manifest.json")

async def generate_voice(text, voice_key, output_path):
    voice = VOICES.get(voice_key, VOICES["european"])
    # Adjusting rate and pitch for a more professional, natural feel
    communicate = edge_tts.Communicate(text, voice, rate="+0%", pitch="+0Hz")
    await communicate.save(output_path)

def extract_vo_lines():
    vo_lines = []
    # Simple regex to find vo strings in .ts files
    # In a production environment, we might use a proper TS parser
    vo_regex = re.compile(r'vo:\s*[\'"](.*?)[\'"]', re.DOTALL)
    
    for ts_file in DATA_DIR.glob("*.ts"):
        if ts_file.name == "types.ts" or ts_file.name == "index.ts":
            continue
        content = ts_file.read_text()
        matches = vo_regex.findall(content)
        for match in matches:
            # Clean up newlines and extra spaces in the extracted string
            clean_text = " ".join(match.split())
            if clean_text:
                vo_lines.append(clean_text)
    
    return list(set(vo_lines)) # Unique lines only

async def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    lines = extract_vo_lines()
    print(f"Found {len(lines)} unique narration lines.")
    
    manifest = {}
    if MANIFEST_PATH.exists():
        try:
            manifest = json.loads(MANIFEST_PATH.read_text())
        except:
            manifest = {}

    for text in lines:
        # Default to African voice for branding, can be made configurable
        vkey = "african" 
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
