"""Run this first.  python studio.py
Checks what a film needs (ffmpeg, numpy, pillow, a bold font, Roblox Studio) and puts the film camera into Studio's own
content folder, so one short line loads it in a playtest. Nothing is uploaded and no place is changed."""
import glob, os, shutil, subprocess, sys

def content():
    """content folders of the installed Studios, newest first"""
    found = [d for p in ("%LOCALAPPDATA%/Roblox/Versions/*/content", "%PROGRAMFILES(X86)%/Roblox/Versions/*/content", "/Applications/RobloxStudio.app/Contents/Resources/content",
                         "~/.var/app/org.vinegarhq.Vinegar/data/vinegar/versions/*/content", "~/.local/share/vinegar/versions/*/content") for d in glob.glob(os.path.expandvars(os.path.expanduser(p)))]
    studio = [d for d in found if sys.platform != "win32" or os.path.exists(os.path.join(os.path.dirname(d), "RobloxStudioBeta.exe"))]
    return sorted(studio, key=os.path.getmtime, reverse=True)

def camera():
    """director.luau as a model file in every Studio; returns how many"""
    source = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "director.luau"), encoding="utf-8").read()
    assert "]]>" not in source
    model = ('<roblox version="4"><Item class="ModuleScript" referent="0"><Properties><string name="Name">Director</string>'
             f'<ProtectedString name="Source"><![CDATA[{source}]]></ProtectedString></Properties></Item></roblox>')
    done = 0
    for d in content():
        try:
            os.makedirs(os.path.join(d, "cinematic"), exist_ok=True)
            with open(os.path.join(d, "cinematic", "director.rbxmx"), "w", encoding="utf-8") as f: f.write(model)
            done += 1
        except OSError as e: print(f"  {d}: {e}")
    return done

if __name__ == "__main__":
    ok = True
    def line(good, text, help=""):
        global ok
        ok = ok and good; print(("ok       " if good else "MISSING  ") + text + ("" if good else ": " + help))
    for tool in ("ffmpeg", "ffprobe"): line(bool(shutil.which(tool)), tool, "Windows: winget install Gyan.FFmpeg | Mac: brew install ffmpeg | Linux: apt install ffmpeg. Then open a new terminal")
    for name, package in (("numpy", "numpy"), ("PIL", "pillow")):
        try: __import__(name); line(True, package)
        except ImportError: line(False, package, f"{os.path.basename(sys.executable)} -m pip install {package}")
    n = camera()
    line(n > 0, "Roblox Studio", "not found. The cutting works without it; for the camera paste director.luau into the command bar yourself")
    if n: print('\nLoad the camera (playtest, Client):\nreturn require(game:GetObjects("rbxasset://cinematic/director.rbxmx")[1])')
    sys.exit(0 if ok else 1)
