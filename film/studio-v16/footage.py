"""footage.py: the potter's reel on the clips. Six recordings from Mixkit under the Mixkit Stock Video Free License (commercial use allowed, no credit
needed, passing the files on is not): they stay out of git, this script fetches them and cuts them into pictures.   python film/studio-v16/footage.py [folder with <id>.mp4]"""
import subprocess, sys, urllib.request
from pathlib import Path
D = Path(__file__).parent; OUT = D / "clips"; SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else D / "footage"; SRC.mkdir(exist_ok=True)
# id, best size, where to start in it: kneading, on the wheel, the opening, the foot, the neck, the finished vase, and three of them again later on
CLIPS = ((1971, 720, 2), (1973, 1080, 1.2), (1974, 1080, 1), (1977, 720, 2), (1973, 1080, 4.2), (1974, 1080, 5.5), (1977, 720, 9), (1980, 720, 3), (1979, 1080, 1))
for n, (i, q, start) in enumerate(CLIPS):
    f = SRC / f"{i}.mp4"
    if not f.exists():
        print("fetch", i); r = urllib.request.Request(f"https://assets.mixkit.co/videos/{i}/{i}-{q}.mp4", headers={"User-Agent": "Mozilla/5.0"}); f.write_bytes(urllib.request.urlopen(r, timeout=120).read())
    o = OUT / str(n); o.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(start), "-i", str(f), "-t", "5", "-vf", "fps=12,scale=960:540:force_original_aspect_ratio=increase,crop=960:540,eq=saturation=1.18:contrast=1.04:brightness=.02", "-q:v", "4", "-start_number", "0", str(o / "%02d.jpg")], check=True)
    print(n, i, len(list(o.glob("*.jpg"))))
