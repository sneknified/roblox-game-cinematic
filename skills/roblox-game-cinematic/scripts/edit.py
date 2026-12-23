"""Cuts a trailer from director.luau recordings.  python edit.py plan.json out.mp4 [--draft]   |   python edit.py --clips recording.mp4
--draft = a third of the size and 30 fps: ready in seconds, for checking cuts and words.
Everything in the plan is counted in beats, so the cuts fit the sound that is added later in TikTok. The film is silent unless the
plan names a "music" file. See references/plan.md."""
import hashlib, json, os, re, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FPS = 60

def run(*a):
    try: return subprocess.run(a, capture_output=True, check=True).stdout
    except FileNotFoundError: sys.exit(f"{a[0]} is missing: python studio.py says how to get it")
    except subprocess.CalledProcessError as e: sys.exit(f"{a[0]} failed: {e.stderr.decode(errors='ignore').strip()[-400:]}")
def probe(path):
    s = json.loads(run("ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height:format=duration", "-of", "json", path))
    return s["streams"][0]["width"], s["streams"][0]["height"], float(s["format"]["duration"])

def clips(path):
    """[(start, end)] of every shot: the parts between the magenta clapper. Remembered until the recording changes"""
    f = os.stat(path); note = os.path.join(tempfile.gettempdir(), "cinematic-" + hashlib.md5(f"{os.path.abspath(path)}|{f.st_size}|{f.st_mtime_ns}|2".encode()).hexdigest() + ".json")
    try: return [tuple(x) for x in json.load(open(note))]
    except (OSError, ValueError): pass
    out = find_clips(path)
    with open(note, "w") as n: json.dump(out, n)
    return out

def find_clips(path):
    FPS = 60  # always: a draft has to get the same cuts as the finished film
    raw = np.frombuffer(run("ffmpeg", "-v", "error", "-i", path, "-vf", f"fps={FPS},scale=16:16", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"), np.uint8).reshape(-1, 256, 3).astype(int)
    m = raw.mean(1); clap = (m[:, 0] > 190) & (m[:, 2] > 190) & (m[:, 1] < 60)
    if not clap.any(): return [(0, len(clap) / FPS)]  # filmed without the director: all of it is one shot
    out, start, seen = [], None, False
    for i, c in enumerate(clap):  # a shot has a clapper before AND after it
        if c and start is not None:
            if (i - start) / FPS > .3: out.append((round((start + 3) / FPS, 3), round((i - 3) / FPS, 3)))
            start = None
        elif not c and seen and start is None: start = i
        seen = seen or bool(c)
    return out

def font_path(wanted):
    if wanted: return wanted
    home = os.environ.get("LOCALAPPDATA", "")
    found = []
    for root in (os.path.join(home, "Roblox", "Versions"), "/Applications/RobloxStudio.app/Contents/Resources"):
        for folder, _, files in os.walk(root):
            found += [os.path.join(folder, f) for f in files if f.lower().startswith("buildersans-extrabold")]
    for f in found + ["C:/Windows/Fonts/ariblk.ttf", "/System/Library/Fonts/Supplemental/Arial Black.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]:
        if os.path.exists(f): return f
    sys.exit("No bold font found: put \"font\": \"path\" in the plan")

def text_mask(text, w, h, font, y=.46, size=.13, width=.8, sub=None):
    """white letters on black, as large as `width` of the picture allows; TikTok's buttons cover the right edge and the bottom"""
    lines, px = text.split("\n"), int(h * size if h > w else h * size * 1.5)
    while True:
        f = ImageFont.truetype(font, px)
        if max(f.getlength(l) for l in lines) <= w * width or px < 20: break
        px -= 4
    m = Image.new("L", (w, h)); d = ImageDraw.Draw(m); step = px * .98
    for i, l in enumerate(lines): d.text((w / 2, h * y + (i - (len(lines) - 1) / 2) * step), l, font=f, fill=255, anchor="mm")
    if sub:  # small, wide letters under the title
        f = ImageFont.truetype(font, max(9, int(px * .3))); gap = px * .09; length = sum(f.getlength(c) + gap for c in sub) - gap
        x, below = (w - length) / 2, h * y + len(lines) / 2 * step + px * .16
        for c in sub: d.text((x, below), c, font=f, fill=255, anchor="lm"); x += f.getlength(c) + gap
    return m

EMOJI = re.compile("([\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF][\uFE0F\U0001F3FB-\U0001F3FF]*)")
def caption(text, w, h, font, y, size=.026):
    """a small meme caption, emoji in colour: (picture with transparency, top)"""
    px = int(h * size if h > w else h * size * 1.5); normal = ImageFont.truetype(font, px)
    faces = [f for f in ("C:/Windows/Fonts/seguiemj.ttf", "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", "/System/Library/Fonts/Apple Color Emoji.ttc") if os.path.exists(f)]
    if EMOJI.search(text) and not faces: sys.exit("No emoji font found: leave the emoji out of the caption")
    def emoji(c):  # some of these fonts have one size only
        for s in (px, 109, 160):
            try: f = ImageFont.truetype(faces[0], s); break
            except OSError: continue
        im = Image.new("RGBA", (s * 2, s * 2)); ImageDraw.Draw(im).text((s, s), c, font=f, embedded_color=True, anchor="mm")
        im = im.crop(im.getbbox()); return im.resize((max(1, round(px * im.width / im.height)), px), Image.LANCZOS)
    rows = text.split("\n"); out = Image.new("RGBA", (w, int(px * 1.45 * len(rows)))); d = ImageDraw.Draw(out)
    for n, row in enumerate(rows):
        parts = [emoji(p) if EMOJI.fullmatch(p) else p for p in EMOJI.split(row) if p]
        x = (w - sum(p.width if isinstance(p, Image.Image) else normal.getlength(p) for p in parts)) / 2; mid = (n + .5) * px * 1.45
        for p in parts:
            if isinstance(p, Image.Image): out.alpha_composite(p, (round(x), round(mid - px / 2))); x += p.width
            else: d.text((x, mid), p, font=normal, fill="white", anchor="lm", stroke_width=max(1, px // 14), stroke_fill="black"); x += normal.getlength(p)
    return out, max(0, int(h * y - out.height / 2))

def inside(plan):
    """size of the moving picture: all of it, or a part with black around it ("frame": 1 = square, 2.35 = cinema)"""
    W, H = plan["size"]; ratio = plan.get("frame")
    if not ratio: return W, H
    w, h = min(W, H * ratio), min(H, W / ratio)
    return round(w / 2) * 2, round(h / 2) * 2

def ready(m, h):
    """a text mask, prepared once: only the pixels of the letters are calculated in every frame"""
    glow = m.filter(ImageFilter.GaussianBlur(h / 110)); area = glow.getbbox()
    letters, shade = m.crop(area), glow.crop(area).point(lambda v: v // 2)
    a = np.asarray(letters, np.float32).ravel() / 255; at = np.flatnonzero(a)
    dim = (1 - np.asarray(shade, np.float32).ravel()[at] / 255)
    return area, shade, letters, at, a[at], dim

def paint(frame, mask, style):
    """style "flip": the letters show the picture in opposite colours, pushed until they can be read; "white": plain white"""
    area, shade, letters, at, a, dim = mask
    x0, y0, x1, y1 = area; cut = np.ascontiguousarray(frame[y0:y1, x0:x1]); part = Image.fromarray(cut); box = cut.reshape(-1, 3)
    if style != "white":
        x = box[at].astype(np.float32); light = x @ np.full(3, 1 / 3, np.float32)
        push = np.clip((130 - np.abs(255 - light - light * dim)) / 130, 0, .85)
        ink = x * (dim * (1 - a) - a * (1 - push))[:, None] + (255 * a)[:, None]
    part.paste((0, 0, 0), mask=shade)
    if style == "white": part.paste((255, 255, 255), mask=letters)
    done = np.array(part)
    if style != "white": done.reshape(-1, 3)[at] = ink.clip(0, 255).astype(np.uint8)
    whole = frame.copy(); whole[y0:y1, x0:x1] = done
    return whole

def render(job):
    plan, clip, first, count, target, spans = job
    global FPS
    FPS = plan["fps"]
    beat = 60 / plan["bpm"]; total = plan["total"]; fullW, fullH = plan["size"]; W, H = inside(plan)
    a, b = spans[clip.get("shot", 1) - 1]
    a += clip.get("from", 0); b = min(b, a + clip["take"]) if "take" in clip else b
    speed = (b - a) / (count / FPS)
    look = plan.get("grade", {})
    r = np.hypot(*np.meshgrid(np.linspace(-1, 1, W), np.linspace(-1, 1, H))) ** 2
    corners = np.zeros((H, W, 4), np.uint8); corners[..., 3] = 255 * look.get("vignette", .3) * np.clip(r / 2 - .25, 0, 1)
    Image.fromarray(corners).save(target + ".png")
    vf = (f"[0:v]setpts=(PTS-STARTPTS)/{speed},fps={FPS},{f"tmix=frames={round(clip['calm'] * FPS)}," if clip.get("calm") else ""}scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},"
          f"eq=contrast={look.get('contrast', 1.06)}:saturation={look.get('saturation', 1.12)}:brightness={look.get('brightness', 0)}[v];[v][1:v]overlay=format=auto")
    src = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(a), "-t", str(b - a), "-i", clip["src"], "-i", target + ".png", "-an", "-filter_complex", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    dst = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{fullW}x{fullH}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", "-threads", "2", target], stdin=subprocess.PIPE)
    masks, last = {}, None
    for i in range(count):
        raw = src.stdout.read(W * H * 3)
        frame = np.frombuffer(raw, np.uint8).reshape(H, W, 3) if len(raw) == W * H * 3 else last
        if frame is None: raise RuntimeError(f"no picture in {clip['src']} shot {clip.get('shot', 1)}")
        last = frame; n = first + i
        punch = clip.get("punch", .05) * max(0, 1 - i / FPS / .15) ** 2           # a cut lands with a tiny zoom
        jolt = clip.get("shake", 0) * W / 1080 * max(0, 1 - i / FPS / .43)
        if punch > .001 or jolt > .5:
            z = 1 + punch + jolt / 500; w, h = W / z, H / z
            x = (W - w) / 2 + jolt * np.sin(i * 2.6) * (W - w) / max(W - w, 1) * min(1, (W - w) / 2 / max(jolt, 1)); y = (H - h) / 2 + jolt * np.cos(i * 3.1) * min(1, (H - h) / 2 / max(jolt, 1))
            x, y = np.clip(x, 0, W - w), np.clip(y, 0, H - h)
            frame = np.asarray(Image.fromarray(frame).resize((W, H), Image.BILINEAR, (x, y, x + w, y + h)))
        flash = clip.get("flash", 0) * max(0, 1 - i / FPS / .23)
        if flash: frame = (frame + (255 - frame.astype(np.float32)) * flash).astype(np.uint8)
        if (W, H) != (fullW, fullH):
            whole = np.zeros((fullH, fullW, 3), np.uint8); left, top = (fullW - W) // 2, (fullH - H) // 2
            whole[top:top + H, left:left + W] = frame; frame = whole
        for t in plan.get("texts", []):
            if round(t["at"] * beat * FPS) <= n < round((t["at"] + t["beats"]) * beat * FPS):
                key = json.dumps(t)
                if t.get("style") == "caption":
                    if key not in masks: masks[key] = caption(t["text"], fullW, fullH, plan["font"], t.get("y", max(.13, (fullH - H) / 2 / fullH - .025)), t.get("size", .026))
                    canvas = Image.fromarray(frame); canvas.paste(masks[key][0], (0, masks[key][1]), masks[key][0]); frame = np.asarray(canvas)
                    continue
                if key not in masks:
                    masks[key] = ready(text_mask(t["text"], fullW, fullH, plan["font"], t.get("y", .46), t.get("size", .13), t.get("width", .8), t.get("sub")), fullH)
                frame = paint(frame, masks[key], t.get("style", "flip"))
        o, c = plan.get("open", 0) * beat * FPS, plan.get("close", 0) * beat * FPS   # the eye opens and shuts: black bars
        k = min(1 - (1 - min(n / o, 1)) ** 2 if o else 1, min((total - 1 - n) / c, 1) ** 2 if c else 1)
        if k < 1:
            frame = frame.copy(); bar = int(fullH / 2 * (1 - max(k, .012 if n < total / 2 else 0))); frame[:bar] = 0; frame[fullH - bar:] = 0
        come, go = plan.get("fade_in", 0) * beat * FPS, plan.get("fade_out", 0) * beat * FPS
        k = min((n + 1) / come if come else 1, (total - 1 - n) / go if go else 1)
        if k < 1: frame = (frame * max(k, 0)).astype(np.uint8)
        dst.stdin.write(frame.tobytes())
    src.kill(); dst.stdin.close()
    if dst.wait(): raise RuntimeError("encoding failed: " + target)
    return target

KEYS = {"plan": "bpm size frame fade_in fade_out open close font grade music clips texts", "clip": "src shot beats from take punch flash shake calm", "text": "text at beats y size width style sub"}
def mistakes(plan):
    """what is wrong with a plan, in words: a typo would otherwise be ignored without a sound"""
    out = [f'"{k}" is missing' for k in ("bpm", "clips") if not plan.get(k)]
    for kind, items in (("plan", [plan]), ("clip", plan.get("clips", [])), ("text", plan.get("texts", []))):
        need = {"clip": ("src", "beats"), "text": ("text", "at", "beats")}.get(kind, ())
        for n, item in enumerate(items, 1):
            name = "plan" if kind == "plan" else f"{kind} {n}"
            out += [f'{name}: unknown word "{k}" (known: {KEYS[kind]})' for k in item if k not in KEYS[kind].split() and not k.startswith("_")] + [f'{name}: "{k}" is missing' for k in need if k not in item]
    return out

def main(plan_path, out, draft=False):
    global FPS
    plan = json.load(open(plan_path, encoding="utf-8")); base = os.path.dirname(os.path.abspath(plan_path))
    local = lambda p: p if os.path.isabs(p) else os.path.join(base, p)
    if mistakes(plan): sys.exit("\n".join(mistakes(plan)))
    beat = 60 / plan["bpm"]; plan.setdefault("size", [1080, 1920])
    if draft: plan["size"] = [n // 6 * 2 for n in plan["size"]]
    plan["fps"] = FPS = 30 if draft else FPS
    plan["font"] = font_path(plan.get("font") and local(plan["font"]))
    for c in plan["clips"]: c["src"] = local(c["src"])
    films = sorted({c["src"] for c in plan["clips"]}); lost = [f for f in films if not os.path.exists(f)]
    if lost: sys.exit("not found: " + ", ".join(lost))
    with ThreadPoolExecutor(3) as pool: spans = dict(zip(films, pool.map(clips, films)))
    edges, at = [0], 0
    for i, c in enumerate(plan["clips"], 1):
        if not 1 <= c.get("shot", 1) <= len(spans[c["src"]]): sys.exit(f"clip {i}: {os.path.basename(c['src'])} has only {len(spans[c['src']])} shots")
        at += c["beats"]; edges.append(round(at * beat * FPS))
    plan["total"] = edges[-1]
    with tempfile.TemporaryDirectory() as tmp:
        jobs = [(plan, c, edges[i], edges[i + 1] - edges[i], os.path.join(tmp, f"{i:03}.mp4"), spans[c["src"]]) for i, c in enumerate(plan["clips"])]
        with ProcessPoolExecutor(max(1, min(5, (os.cpu_count() or 4) - 2))) as pool: parts = list(pool.map(render, jobs))
        listing = os.path.join(tmp, "list.txt"); open(listing, "w").write("".join(f"file '{p}'\n".replace("\\", "/") for p in parts))
        sound = ["-i", local(plan["music"]), "-map", "0:v", "-map", "1:a", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "44100", "-c:a", "aac", "-b:a", "192k", "-shortest"] if plan.get("music") else ["-an"]
        run("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", listing, *sound, "-c:v", "copy", "-movflags", "+faststart", out)
    w, h, seconds = probe(out); want = edges[-1] / FPS
    print(f"{out}: {w}x{h}, {seconds:.2f} s, {len(jobs)} clips, {os.path.getsize(out) / 1e6:.1f} MB" + ("" if plan.get("music") else f", silent: add a sound with about {plan['bpm']} bpm in TikTok"))
    assert (w, h) == tuple(plan["size"]) and abs(seconds - want) < .15, f"expected {plan['size']} and {want:.2f} s"

if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--clips":
        for n, (a, b) in enumerate(clips(sys.argv[2]), 1): print(f"shot {n}: {a:.2f} - {b:.2f} ({b - a:.2f} s)")
    elif len(sys.argv) in (3, 4) and sys.argv[3:] in ([], ["--draft"]): main(sys.argv[1], sys.argv[2], len(sys.argv) == 4)
    elif sys.argv[1:] == ["--test"]:
        assert mistakes({"bpm": 120, "clips": [{"src": "a.mp4", "beats": 1}], "texts": [{"text": "A", "at": 0, "beats": 1}]}) == [] and len(mistakes({"clips": [{"scr": 1, "beats": 1}]})) == 3
        m = Image.new("L", (90, 90)); ImageDraw.Draw(m).rectangle((30, 30, 60, 60), fill=255)
        for grey in (0, 120, 255):  # letters can be read on black, grey and white, and nothing far away changes
            was = np.full((90, 90, 3), grey, np.uint8); now = paint(was, ready(m, 90 * 11), "flip")
            assert abs(int(now[45, 45, 0]) - int(now[45, 26, 0])) > 90 and (now[0, 0] == was[0, 0]).all(), grey
        print("edit.py ok")
    else: sys.exit(__doc__)
