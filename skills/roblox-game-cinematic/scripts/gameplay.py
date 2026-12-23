"""A gameplay video for the game's own page on Roblox: real recordings, hard cuts, the game's own sound, nothing added.
python gameplay.py out.mp4 match.mp4:0-9.6 lobby.mp4:0.4-2.6 match.mp4:20-24.5
Checks the limits of Creator Hub (December 2026): mp4, 16:9, 640x360 to 1920x1080, at most 60 seconds and 100 MB, about 15 Mbps."""
import json, os, re, subprocess, sys

def probe(path):
    d = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height:format=duration,size", "-of", "json", path], capture_output=True, check=True).stdout)
    v = next(s for s in d["streams"] if s["codec_type"] == "video")
    return v["width"], v["height"], float(d["format"]["duration"]), int(d["format"]["size"]), any(s["codec_type"] == "audio" for s in d["streams"])

def problems(w, h, seconds, size):
    out = []
    if abs(w / h - 16 / 9) > .002: out.append(f"{w}x{h} is not 16:9")
    if not (640 <= w <= 1920 and 360 <= h <= 1080): out.append(f"{w}x{h} is outside 640x360 to 1920x1080")
    if seconds > 60: out.append(f"{seconds:.1f} s is longer than 60 s")
    if size > 100e6: out.append(f"{size / 1e6:.0f} MB is more than 100 MB")
    return out

def main(out, parts):
    inputs, chain, joined = [], [], ""
    for i, part in enumerate(parts):
        m = re.fullmatch(r"(.+):([\d.]+)-([\d.]+)", part)
        if not m: sys.exit(f'"{part}": write file.mp4:start-end in seconds')
        path, a, b = m[1], float(m[2]), float(m[3]); _, _, length, _, sound = probe(path)
        if not 0 <= a < b <= length + .05: sys.exit(f"{path} is {length:.1f} s long, {a}-{b} does not fit")
        inputs += ["-ss", str(a), "-t", f"{b - a:.3f}", "-i", path]
        chain.append(f"[{i}:v]fps=30,scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,setsar=1,format=yuv420p,trim=duration={b - a:.3f}[v{i}]")
        fade = f"afade=t=in:d=0.04,afade=t=out:st={b - a - .05:.3f}:d=0.05"
        chain.append((f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,apad," if sound else "anullsrc=r=48000:cl=stereo,") + f"atrim=duration={b - a:.3f},{fade}[a{i}]")
        joined += f"[v{i}][a{i}]"
    chain.append(f"{joined}concat=n={len(parts)}:v=1:a=1[v][a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(chain), "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "fast", "-b:v", "14M", "-maxrate", "15M", "-bufsize", "20M",
                    "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out], check=True)
    w, h, seconds, size, _ = probe(out); bad = problems(w, h, seconds, size)
    print(f"{out}: {w}x{h}, {seconds:.1f} s, {size / 1e6:.0f} MB, {size * 8 / seconds / 1e6:.1f} Mbps - " + ("NOT OK: " + "; ".join(bad) if bad else "fits Roblox's limits"))
    if bad: sys.exit(1)

if __name__ == "__main__":
    assert problems(1920, 1080, 30, 5e7) == [] and len(problems(1080, 1920, 61, 2e8)) == 4
    if len(sys.argv) < 3: sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2:])
