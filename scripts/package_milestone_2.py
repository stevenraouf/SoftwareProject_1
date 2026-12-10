"""Package the reviewed working tree for a local Milestone 2 submission."""

from pathlib import Path
import hashlib
import os
import subprocess
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "output/submission/AERIS_MILESTONE_2.zip"
MAX_BYTES = 10_000_000
HANDBOOK = "output/pdf/AERIS_PROJECT_HANDBOOK.pdf"
EXCLUDED = {"node_modules", ".git", ".next", ".certs", "dist", ".local", "coverage",
            "storage", "test-results", "playwright-report", "__pycache__"}
REQUIRED = {HANDBOOK, "AI_PROMPTS.txt", "README.md", "START_AERIS.cmd", ".env.example",
            "backend/package-lock.json", "backend/data/reference.json",
            "frontend/package-lock.json", "frontend/.env.example",
            "docs/milestone-2/ACCEPTANCE.md", "docs/milestone-2/HANDOVER.md",
            "docs/milestone-2/DECEMBER_ACCEPTANCE.md", "docs/milestone-2/CLOUD_DEMO.md",
            "render.yaml", "frontend/scripts/serve-hosted.mjs"}


def submission_file(name):
    path = Path(name)
    if name.startswith("output/"):
        return name == HANDBOOK
    if any(part in EXCLUDED for part in path.parts):
        return False
    if path.name.startswith(".env") and path.name != ".env.example":
        return False
    if path.suffix.lower() in {".log", ".key", ".pem", ".pfx", ".lnk", ".zip", ".tsbuildinfo"}:
        return False
    # The dated local audit includes raw tool output. Its summary stays with the repository.
    if name.startswith("docs/verification/2026-11-25/"):
        return False
    if name.startswith("docs/milestone-2/") and path.suffix.lower() in {".png", ".jpg", ".jpeg"}:
        return False
    if len(path.parts) == 1:
        return name in {".env.example", ".gitattributes", ".gitignore", ".nvmrc",
                        "README.md", "AI_PROMPTS.txt", "START_AERIS.cmd",
                        "START_STRIPE_TEST.cmd", "START_SWAGGER.cmd", "render.yaml"}
    return path.parts[0] in {".github", ".vscode", "Objectives", "backend", "docs", "frontend", "scripts"}


def main():
    names = subprocess.check_output(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
        cwd=ROOT,
    ).decode().split("\0")
    files = sorted({name for name in names if name and submission_file(name) and (ROOT / name).is_file()})
    missing = REQUIRED.difference(files)
    if missing:
        raise SystemExit(f"Missing submission inputs: {', '.join(sorted(missing))}")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=OUTPUT.parent, delete=False) as temp:
        draft = Path(temp.name)
    try:
        with ZipFile(draft, "w", compression=ZIP_DEFLATED, compresslevel=9) as archive:
            for name in files:
                archive.write(ROOT / name, arcname=name)
        with ZipFile(draft) as archive:
            for name in files:
                if archive.read(name) != (ROOT / name).read_bytes():
                    raise RuntimeError(f"Archived file differs from working tree: {name}")
        size = draft.stat().st_size
        if size > MAX_BYTES:
            raise SystemExit(f"Archive exceeds the compact upload target: {size:,} bytes")
        digest = hashlib.sha256(draft.read_bytes()).hexdigest()
        os.replace(draft, OUTPUT)
        print(f"{OUTPUT}\n{len(files)} files, {size:,} bytes\nSHA-256 {digest}")
    finally:
        draft.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
