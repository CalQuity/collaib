"""Render this project's trusted demo assets with a confirmed collaib selection."""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
board = json.loads((HERE / "boards" / "homepage.json").read_text())
response = json.loads(Path(sys.argv[1]).read_text())
if response["id"] != board["id"] or response["action"] != "choose":
    raise ValueError("Confirm the homepage direction first")
choices = {pick["part"]: pick["option"] for pick in response["selections"]}
options = {o["name"]: o for o in board["options"]}
if response["base"] != "Editorial":
    raise ValueError("This implementation is for the editorial frame")
page = (HERE / "editorial.template").read_text()
for i, part in enumerate(board["parts"]):
    option = options[choices[part]]
    if option["values"][i] != next(p["value"] for p in response["selections"] if p["part"] == part):
        raise ValueError("The cited option changed. Reconcile before rendering.")
    page = page.replace("{{" + part + "}}", option["slots"][i])
(HERE.parent / "homepage" / "index.html").write_text(page, encoding="utf-8")

