"""What makes a reference video work, in numbers and one picture.  python study.py video.mp4 [frames per second]
Writes video.sheet.jpg (every frame with its time) and prints length, cuts and loudness. Read the words and the camera work off the sheet."""
import json, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
def run(*a):
    try: return subprocess.run(a, capture_output=True)
    except FileNotFoundError: sys.exit(f"{a[0]} is missing: python studio.py says how to get it")
def flashes(light, fps):
    """(most flashes within one second, the second it starts). A flash = the picture gets clearly brighter and darker again (or the other way round)"""
    turns, low, high, way = [], light[0], light[0], 0
    for i, x in enumerate(light):
        low, high = min(low, x), max(high, x)
        if way <= 0 and x - low > 20: turns.append(i); way, high = 1, x
        elif way >= 0 and high - x > 20: turns.append(i); way, low = -1, x
    return max(((sum(i <= j < i + fps for j in turns) // 2, round(i / fps, 1)) for i in turns), default=(0, 0))
def study(path, fps=None):
    if not os.path.exists(path): sys.exit("not found: " + path)
    info = json.loads(run("ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height:format=duration", "-of", "json", path).stdout)
    v = next(s for s in info["streams"] if s["codec_type"] == "video"); seconds = float(info["format"]["duration"])
    fps = fps or max(1, min(3, 45 / seconds)); w = 170 if v["height"] > v["width"] else 340; h = round(w * v["height"] / v["width"] / 2) * 2; cols = 1700 // w
    raw = run("ffmpeg", "-v", "error", "-i", path, "-vf", f"fps={fps},scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-").stdout
    n = len(raw) // (w * h * 3); sheet = Image.new("RGB", (cols * w, -(-n // cols) * h)); d = ImageDraw.Draw(sheet); f = ImageFont.load_default(16)
    for i in range(n):
        x, y = i % cols * w, i // cols * h
        sheet.paste(Image.frombytes("RGB", (w, h), raw[i * w * h * 3:(i + 1) * w * h * 3]), (x, y)); d.rectangle((x, y, x + 44, y + 20), fill="black"); d.text((x + 3, y + 1), f"{i / fps:.1f}", fill="yellow", font=f)
    out = os.path.splitext(path)[0] + ".sheet.jpg"; sheet.save(out, quality=86)
    log = run("ffmpeg", "-hide_banner", "-i", path, "-vf", "scdet=threshold=12", "-an", "-f", "null", "-").stderr.decode(errors="ignore")
    cuts = [round(float(x), 2) for x in re.findall(r"scd\.time: ([0-9.]+)", log)]
    print(f"{path}: {v['width']}x{v['height']}, {seconds:.1f} s, {len(cuts)} cuts at {cuts}\n  sheet: {out}")
    light = run("ffmpeg", "-v", "error", "-i", path, "-vf", "fps=30,scale=2:2:flags=area,format=gray", "-f", "rawvideo", "-").stdout
    worst, when = max(flashes([*light[k::4]], 30) for k in range(4)) if light else (0, 0)  # quarters: small sparkles do no harm
    print(f"  flashes: at most {worst} in a second" + (f" (at {when} s) - TOO MANY, big flashes can cause seizures: at most 3. Change or slow down that shot" if worst > 3 else ""))
    if any(s["codec_type"] == "audio" for s in info["streams"]):
        loud = re.findall(r"I:\s+(-?[0-9.]+) LUFS", run("ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn", "-af", "ebur128", "-f", "null", "-").stderr.decode(errors="ignore"))
        print(f"  loudness: {loud[-1] if loud else '?'} LUFS (TikTok plays about -14)")
def self_test():
    assert flashes([0] * 30, 30)[0] == 0 and flashes([0] * 15 + [255] * 15, 30)[0] == 0  # nothing, one cut
    assert flashes([0, 0, 0, 255, 255, 255] * 5, 30)[0] >= 4 and flashes([100, 105] * 15, 30)[0] == 0  # strobe, noise
if __name__ == "__main__":
    self_test()
    if len(sys.argv) < 2: sys.exit(__doc__)
    study(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else None)
