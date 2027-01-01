"""Copy only the reviewed HTTP runtime. Run from the repository root."""
import sys
import shutil
from pathlib import Path

dest = Path(sys.argv[1])
dest.mkdir(parents=True)
for name in ['main.py', 'finance.py', 'requirements.txt', 'index.html', 'app.js', 'style.css', 'vercel.json']:
    (dest / name).parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(Path("hosted") / name, dest / name)
