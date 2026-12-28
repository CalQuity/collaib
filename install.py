"""Install one bundled Collaib skill without replacing existing files."""
import argparse
from pathlib import Path
import subprocess
import sys
from zipfile import ZipFile

if sys.version_info < (3, 10):
    sys.exit("Collaib requires Python 3.10 or newer.")

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("agent", choices=["codex", "claude"])
scope = parser.add_mutually_exclusive_group()
scope.add_argument("--project", type=Path, default=Path.cwd(), help="Existing project directory (default: current directory)")
scope.add_argument("--user", action="store_true", help="Install in your home directory")
parser.add_argument("--check", action="store_true", help="Verify only, without installing")
args = parser.parse_args()
base = Path.home() if args.user else args.project.expanduser().resolve()
if not base.is_dir():
    parser.error("Choose an existing project directory.")
claude = args.agent == "claude"
dest = base / (".claude" if claude else ".agents") / "skills" / "collaib"
archive = Path(__file__).with_name("collaib-claude-code.zip" if claude else "collaib.zip")
prefix = ".claude/skills/collaib/" if claude else "collaib/"
files = ["SKILL.md", "scripts/collaib.py", "references/board.md",
         "assets/index.html", "assets/app.js", "assets/style.css"]
if not claude:
    files.append("agents/openai.yaml")

with ZipFile(archive) as bundle:
    contents = {name: bundle.read(prefix + name) for name in files}

if dest.exists() or dest.is_symlink() or args.check:
    for name, expected in contents.items():
        path = dest / name
        if not path.is_file() or path.read_bytes() != expected:
            sys.exit(f"Missing or different file: {path}. No changes made. See INSTALL.md.")
    print(f"Verified existing files at {dest}")
else:
    dest.mkdir(parents=True, exist_ok=False)
    for name, data in contents.items():
        path = dest / name
        path.parent.mkdir(exist_ok=True)
        with path.open("xb") as output:
            output.write(data)
    print(f"Installed at {dest}")

subprocess.run([sys.executable, str(dest / "scripts/collaib.py"), "--help"],
               check=True, stdout=subprocess.DEVNULL)
print("CLI check passed. Try", "/collaib" if claude else "$collaib", "in a fresh session.")
