"""Assemble deploy/bundle/: what the hosted service needs and nothing else (aggregates, no loan rows)."""

import json
import shutil

from loandefault.data import ROOT

out = ROOT / "deploy" / "bundle"
web, serving = ROOT / "web" / "dist", ROOT / "data" / "serving"
needed = [web / "index.html", serving / "site.json", serving / "scorer.json"]
for p in needed:
    if not p.exists():
        raise SystemExit(
            f"missing {p}: build the website and run m5_business.py and m6_build.py first"
        )
out.mkdir(parents=True, exist_ok=True)
for item in out.iterdir():
    if item.name != ".git":
        shutil.rmtree(item) if item.is_dir() else item.unlink()
for name in ["Dockerfile", "render.yaml", "requirements.txt"]:
    shutil.copy(ROOT / "deploy" / name, out / name)
shutil.copy(ROOT / "deploy" / "BUNDLE_README.md", out / "README.md")
(out / "src" / "loandefault").mkdir(parents=True)
for name in ["__init__.py", "api.py", "scorer.py"]:
    shutil.copy(ROOT / "src" / "loandefault" / name, out / "src" / "loandefault" / name)
shutil.copytree(web, out / "web" / "dist")
(out / "data" / "serving").mkdir(parents=True)
for name in ("site.json", "scorer.json"):
    shutil.copy(serving / name, out / "data" / "serving" / name)
# the bundle must contain only aggregates: refuse anything that looks like a loan-level table
for p in out.rglob("*.json"):
    j = json.loads(p.read_text("utf-8"))
    assert "LoanId" not in p.read_text("utf-8"), p
size = sum(f.stat().st_size for f in out.rglob("*") if f.is_file() and ".git" not in f.parts)
print(f"bundle ready: {out} ({size / 1e6:.1f} MB)")
