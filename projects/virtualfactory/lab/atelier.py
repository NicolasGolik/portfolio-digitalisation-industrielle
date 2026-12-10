"""Vue locale de la simulation et comparaison de scénarios."""

import argparse
import json
import re
import subprocess
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from uuid import uuid4

from simulation import COLUMNS, DEFAULT_OUTPUT, PRESETS, ROOT, cells, launch, native_log, result, write_run

STATIC = Path(__file__).with_name("atelier.html")
RUN_ID = re.compile(r"[0-9a-f]{12}")
POCKET = re.compile(r"\[(Poche\d+)\]")
FRACTION = re.compile(r"-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?")


class Run:
    def __init__(self, folder, config, jar, scenario, seed):
        self.folder = folder
        self.scenario = scenario
        self.seed = seed
        self.frames = []
        self.position = 0
        self.lock = threading.Lock()
        self.process = launch(config, jar) if config else None

    def status(self):
        return self.process.poll() if self.process else (0 if (self.folder / "ligne.dat").exists() else 1)

    def update(self):
        path = native_log(self.folder, "Instantanes")
        if not path:
            return
        with path.open(encoding="utf-8") as stream:
            stream.seek(self.position)
            while line := stream.readline():
                if not line.endswith("\n"):
                    break
                self.position = stream.tell()
                row = cells(line)
                if len(row) != len(COLUMNS) + 1:
                    continue
                try:
                    t = round(float(row[0]) * 3600, 6)
                except ValueError:
                    continue
                frame = dict(zip(COLUMNS, row[1:]))
                vectors = frame.pop("positions")
                fractions = FRACTION.findall(vectors) if vectors.startswith("{") else []
                frame["poches"] = [
                    {"id": name, "position": float(fraction)}
                    for name, fraction in zip(POCKET.findall(frame.pop("voie")), fractions)
                ]
                frame["t"] = t
                self.frames.append(frame)


def make_handler(output, jar):
    runs = {}
    lock = threading.Lock()

    class Handler(BaseHTTPRequestHandler):
        def send_json(self, status, value):
            data = json.dumps(value, allow_nan=False, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            url = urlparse(self.path)
            if url.path == "/":
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write(STATIC.read_bytes())
                return
            if url.path == "/api/comparaison":
                path = output / "comparaison.json"
                self.send_json(200, json.loads(path.read_text(encoding="utf-8")) if path.exists() else {})
                return
            match = re.fullmatch(r"/api/runs/([^/]+)", url.path)
            if not match or not RUN_ID.fullmatch(match[1]):
                self.send_json(404, {"erreur": "Simulation introuvable"})
                return
            with lock:
                run = runs.get(match[1])
                if run is None:
                    folder = output / "sessions" / match[1]
                    metadata = folder / "parametres.json"
                    if metadata.exists():
                        info = json.loads(metadata.read_text(encoding="utf-8"))
                        run = runs[match[1]] = Run(folder, None, jar, info["scenario"], info["graine"])
            if run is None:
                self.send_json(404, {"erreur": "Simulation introuvable"})
                return
            try:
                offset = max(0, int(parse_qs(url.query).get("depuis", ["0"])[0]))
            except ValueError:
                self.send_json(400, {"erreur": "Position de lecture invalide"})
                return
            with run.lock:
                run.update()
                status = run.status()
                frames = run.frames[offset:offset + 600]
                totals = {}
                if status == 0:
                    row = result(run.folder)
                    totals = {
                        "Cartons": row["[Sortie_Expediee].NumberProcessed"],
                        "Poches expédiées": row["[Compter_Expedition].PochesExpediees"],
                        "TRS (%)": round(100 * row["[Compter_Expedition].TRS"], 1),
                    }
                self.send_json(200, dict(images=frames, prochain=offset + len(frames),
                                         etat=status, bilan=totals, scenario=run.scenario, graine=run.seed))

        def do_POST(self):
            if self.path != "/api/runs":
                self.send_json(404, {"erreur": "Action inconnue"})
                return
            try:
                length = int(self.headers.get("Content-Length", 0))
                if not 0 < length < 4096:
                    raise ValueError
                p = json.loads(self.rfile.read(length))
                name = p["scenario"]
                seed = int(p["graine"])
                duration = int(p["duree"])
                if name not in PRESETS or not 1 <= seed <= 1000000 or not 30 <= duration <= 28800:
                    raise ValueError
                options = PRESETS[name].copy()
                if p.get("cadence"):
                    options["arrival"] = float(p["cadence"])
                    if not 5 <= options["arrival"] <= 120:
                        raise ValueError
            except (TypeError, ValueError, KeyError, OverflowError):
                self.send_json(400, {"erreur": "Paramètres de simulation invalides"})
                return
            with lock:
                if sum(run.status() is None for run in runs.values()) >= 2:
                    self.send_json(409, {"erreur": "Deux simulations sont déjà en cours"})
                    return
                run_id = uuid4().hex[:12]
                folder = output / "sessions" / run_id
                config = write_run(folder, seed, options, duration, observe=True, live=bool(p.get("direct")))
                metadata = folder / "parametres.json"
                info = json.loads(metadata.read_text(encoding="utf-8"))
                metadata.write_text(json.dumps(info | {"scenario": name}, indent=2), encoding="utf-8")
                runs[run_id] = Run(folder, config, jar, name, seed)
            self.send_json(201, {"id": run_id})

        def log_message(self, fmt, *args):
            pass

    def stop():
        for run in runs.values():
            if run.status() is None:
                run.process.terminate()
        deadline = time.monotonic() + 3
        for run in runs.values():
            if run.status() is None:
                try:
                    run.process.wait(max(.01, deadline - time.monotonic()))
                except subprocess.TimeoutExpired:
                    run.process.kill()
                    run.process.wait()
    return Handler, stop


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jar", type=Path, default=ROOT / "JaamSim2026-09.jar")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--port", type=int, default=8765)
    opts = parser.parse_args()
    handler, stop = make_handler(opts.output.resolve(), opts.jar.resolve())
    with ThreadingHTTPServer(("127.0.0.1", opts.port), handler) as server:
        print(f"Atelier : http://127.0.0.1:{opts.port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            stop()
