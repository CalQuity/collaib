#!/usr/bin/env python3
"""Local comparison sessions. Only the CLI can publish new rounds."""
import argparse
import json
import os
from pathlib import Path
import re
import secrets
import sys
import tempfile
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ASSETS = Path(__file__).resolve().parents[1] / "assets"
FILES = {"": ("index.html", "text/html"), "app.js": ("app.js", "text/javascript"),
         "style.css": ("style.css", "text/css")}
MAX_BOARD = 12_000_000


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_once(path, data):
    """An existing round or response is immutable, including across processes."""
    fd, tmp = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(data, stream, ensure_ascii=False, allow_nan=False)
            stream.flush()
            os.fsync(stream.fileno())
        os.link(tmp, path)
    finally:
        os.unlink(tmp)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def string(value, limit=500):
    return isinstance(value, str) and bool(value.strip()) and len(value) <= limit


def spec(path):
    require(path.stat().st_size <= MAX_BOARD, "Board exceeds 12 MB")
    data = read(path)
    require(isinstance(data, dict), "Expected one board object")
    for key, size in [("id", 48), ("title", 130), ("context", 600), ("label", 30)]:
        require(string(data.get(key), size), f"Provide {key} (up to {size} characters)")
    require(re.fullmatch("[a-z][a-z0-9-]*", data["id"]), "Use a lowercase slug for id")
    parts = data.get("parts")
    require(isinstance(parts, list) and 1 <= len(parts) <= 6
            and all(string(k, 32) for k in parts) and len(set(parts)) == len(parts),
            "Provide 1–6 distinct part names")
    options = data.get("options")
    require(isinstance(options, list) and 2 <= len(options) <= 4, "Provide 2–4 options")
    for option in options:
        require(isinstance(option, dict), "Options must be objects")
        for key, size in [("name", 60), ("benefit", 300), ("cost", 300)]:
            require(string(option.get(key), size), f"Each option needs {key} (max {size})")
        values = option.get("values")
        require(isinstance(values, list) and len(parts) == len(values)
                and all(string(s, 400) for s in values), "Supply one value per part, in order")
        if "preview" in option:
            require(string(option["preview"], MAX_BOARD), "Invalid preview")
        if "slots" in option:
            require(isinstance(option["slots"], list) and len(option["slots"]) == len(parts)
                    and all(string(s, MAX_BOARD) for s in option["slots"]),
                    "Use one HTML slot per part")
            require(all("{{" + str(n) + "}}" in option.get("preview", "")
                        for n in range(len(parts))), "Missing {{index}} in preview")
    for field in ["preview", "slots"]:
        require(len({field in option for option in options}) == 1,
                f"Supply {field} for all options or none")
    require(len({o["name"] for o in options}) == len(options), "Duplicate option names")
    require(type(data.get("width", 900)) is int and 320 <= data.get("width", 900) <= 2400
            and type(data.get("height", 630)) is int and 200 <= data.get("height", 630) <= 2400,
            "Use width 320–2400 and height 200–2400")
    return data


def manifest(root):
    return read(root / "session.json")["boards"]


def folder(root, key):
    keys = manifest(root)
    if not key and len(keys) == 1:
        key = keys[0]
    require(key in keys, f"Choose --board from {keys}")
    return root / key


def current(board):
    return max(int(p.stem) for p in board.glob("[0-9]*.json") if p.stem.isdigit())


def reply_path(board, number):
    return board / f"reply-{number}.json"


def response(data, number, raw):
    """Use the original choice labels from disk, never trust labels from the browser."""
    require(isinstance(raw, dict), "Expected an object")
    action = raw.get("action")
    require(action in ("iterate", "choose"), "Choose a mode")
    options, parts = data["options"], data["parts"]
    picks, base = raw.get("picks"), raw.get("base")
    note, comments = raw.get("note", ""), raw.get("comments", {})
    require(isinstance(note, str) and len(note) <= 4000, "Note too long")
    require(isinstance(comments, dict) and len(comments) <= 28, "Invalid comments")

    def check(idx):
        return type(idx) is int and 0 <= idx < len(options)

    require(base is None or check(base), "Invalid starting point")
    require(isinstance(picks, list) and len(picks) == len(parts)
            and all(i is None or check(i) for i in picks), "Invalid parts")
    require(action != "choose" or all(i is not None for i in picks),
            "Pick every part before confirming")
    annotations = []
    for target, text in comments.items():
        match = re.fullmatch(r"([0-3])\.(all|[0-5])", target)
        require(match and string(text, 2000), "Invalid comment")
        i, p = int(match[1]), match[2]
        require(check(i) and (p == "all" or int(p) < len(parts)), "Unknown comment target")
        annotations.append({"option": options[i]["name"],
                            "part": None if p == "all" else parts[int(p)], "text": text})
    require(any(i is not None for i in picks) or note.strip() or annotations,
            "Add feedback or choose a part")
    return {"id": data["id"], "round": number, "question": data["title"],
            "action": action, "base": None if base is None else options[base]["name"],
            "selections": [{"part": parts[p], "option": options[i]["name"],
                            "value": options[i]["values"][p]}
                           for p, i in enumerate(picks) if i is not None],
            "open": [parts[p] for p, i in enumerate(picks) if i is None],
            "comments": annotations, "note": note.strip()}


def create(root, specs):
    keys = [s["id"] for s in specs]
    require(keys and len(set(keys)) == len(keys), "Give each board a unique id")
    root.mkdir(mode=0o700, exist_ok=False)
    for data in specs:
        board = root / data["id"]
        board.mkdir(mode=0o700)
        write_once(board / "1.json", data)
    write_once(root / "session.json", {"boards": keys, "token": secrets.token_urlsafe(24)})


def publish(root, data, previous):
    board = folder(root, data["id"])
    require(previous == current(board) and reply_path(board, previous).exists(),
            "Expected the latest submitted round")
    require(read(reply_path(board, previous))["action"] == "iterate",
            "This decision was confirmed. Start a new session to revisit it.")
    write_once(board / f"{previous+1}.json", data)


def snapshot(root, full):
    result = []
    for name in manifest(root):
        board = root / name
        rounds = []
        for n in range(1, current(board) + 1):
            path = reply_path(board, n)
            if full:
                rounds.append({"spec": read(board / f"{n}.json"),
                               "reply": read(path) if path.exists() else None})
            else:
                rounds.append(path.exists())
        result.append(rounds)
    return result


def submit(root, raw):
    require(isinstance(raw, dict), "Invalid feedback")
    board = folder(root, raw.get("id"))
    n = raw.get("round")
    require(type(n) is int and n == current(board), "This round has changed")
    result = response(read(board / f"{n}.json"), n, raw)
    write_once(reply_path(board, n), result)
    return result


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass  # Keep the session URL out of access logs.

    def respond(self, status, body, mime="application/json"):
        if mime == "application/json":
            body = json.dumps(body, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", "default-src 'none'; script-src 'self'; "
                         "connect-src 'self'; style-src 'self' 'unsafe-inline'; img-src data:; "
                         "frame-src 'self' about:; object-src 'none'; base-uri 'none'; "
                         "form-action 'none'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(body)

    def route(self):
        if self.headers.get("Host") != self.server.address_text:
            return None
        if self.path.startswith(self.server.prefix):
            return self.path[len(self.server.prefix):]
        return None

    def do_GET(self):
        route = self.route()
        if route in FILES:
            name, mime = FILES[route]
            return self.respond(200, (ASSETS / name).read_bytes(), mime)
        if route in ("boards", "changes"):
            return self.respond(200, snapshot(self.server.root, route == "boards"))
        self.respond(404, "Not found")

    def do_POST(self):
        if (self.route() != "feedback" or
                self.headers.get("Origin") != "http://" + self.server.address_text or
                self.headers.get_content_type() != "application/json"):
            return self.respond(403, "Invalid request")
        try:
            self.connection.settimeout(5)
            size = int(self.headers.get("Content-Length", 0))
            require(0 < size <= 300000, "Invalid payload size")
            result = submit(self.server.root, json.loads(self.rfile.read(size)))
        except FileExistsError:
            return self.respond(409, "Already submitted. Reload to see the saved choice.")
        except (ValueError, TypeError, RecursionError, TimeoutError) as exc:
            return self.respond(400, str(exc))
        self.respond(201, result)


def server(root, port):
    http = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    http.root = root
    http.prefix = "/" + read(root / "session.json")["token"] + "/"
    http.address_text = f"127.0.0.1:{http.server_port}"
    return http


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    serve = commands.add_parser("serve", help="Start a board or resume a session")
    serve.add_argument("specs", type=Path, nargs="*")
    serve.add_argument("--session", type=Path)
    serve.add_argument("--port", type=int, default=0)
    status = commands.add_parser("read", help="Read a submitted decision")
    status.add_argument("session", type=Path)
    status.add_argument("--board")
    status.add_argument("--round", type=int)
    status.add_argument("--wait", type=int, default=0, choices=None)
    nxt = commands.add_parser("next", help="Publish the next round to the running board")
    nxt.add_argument("session", type=Path)
    nxt.add_argument("spec", type=Path)
    nxt.add_argument("--after", type=int, required=True)
    args = parser.parse_args()
    if args.command == "serve":
        root = args.session or Path(tempfile.gettempdir()) / ("collaib-" + secrets.token_hex(8))
        if args.specs:
            create(root, [spec(p) for p in args.specs])
        else:
            require(args.session and (root / "session.json").exists(), "Provide specs or a session")
        with server(root, args.port) as http:
            print(json.dumps({"url": "http://" + http.address_text + http.prefix,
                              "session": str(root.resolve()), "boards": manifest(root)}), flush=True)
            http.serve_forever()
    elif args.command == "next":
        publish(args.session, spec(args.spec), args.after)
        print(json.dumps({"published": args.after + 1}))
    else:
        board = folder(args.session, args.board)
        n = current(board) if args.round is None else args.round
        require(1 <= n <= current(board), "Unknown round")
        path = reply_path(board, n)
        end = time.monotonic() + args.wait
        while not path.exists() and time.monotonic() < end:
            time.sleep(.25)
        result = read(path) if path.exists() else {"status": "waiting", "id": board.name, "round": n}
        if n > 1:
            result["prior"] = [read(reply_path(board, i)) for i in range(1, n)]
        print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
    except (ValueError, OSError) as exc:
        sys.exit(f"collaib: {exc}")

