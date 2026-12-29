"""Render the five pictures of the stage demo's clips into ../ui."""
import shutil, subprocess
from pathlib import Path
here = Path(__file__).parent
subprocess.run(["node", str(here.parents[1] / "render.mjs"), str(here), "--subs", "1", "--workers", "1", *[x for i in range(5) for x in ("--still", str(i))]], check=True)
for i in range(5): shutil.copy(here / f"out/still_{i}.00.jpg", here.parent / f"ui/clip{i + 1}.jpg")
shutil.rmtree(here / "out")
