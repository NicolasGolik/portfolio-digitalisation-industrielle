"""Scénarios et exports locaux du jalon 5. Bibliothèque standard uniquement."""

import argparse
import csv
import json
import re
import statistics
import subprocess
from collections import defaultdict
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
ROOT = PROJECT.parents[1]
MODEL = PROJECT / "models/jaamsim/jalons/Jalon5.cfg"
DEFAULT_OUTPUT = ROOT / "outputs/jaamsim/jalon5"
PRESETS = {
    "reference": {},
    "tampons": {"buffer": 16},
    "cadence": {"arrival": 10},
    "priorite_file": {"priority": 0},
    "cartons_500_absents": {"no_cartons_500": True, "orders": [12, 24], "formats": [500, 1000]},
    "reliquat_500": {"orders": [3, 5, 2], "formats": [500, 1000, 500], "no_defects": True},
}
COLUMNS = dict(
    scellage="[Poste_Scellage].State",
    doseuse="[Poste_Remplissage].Cause",
    controle="[Poste_Controle].Cause",
    vibration="[Poste_Scellage].SignalVibration",
    usure="[Poste_Scellage].Usure",
    reparations="[Panne_Scellage].NumberCompleted",
    voie="[Convoyeur_Vers_Controle].EntityList",
    positions="[Convoyeur_Vers_Controle].FractionCompleted",
    file_500="[File_Conditionnement].QueueLength",
    file_1000="[File_Carton_1000].QueueLength",
    cartons="[Sortie_Expediee].NumberProcessed",
    rebuts="[Sortie_Rebut].NumberProcessed + [Rebut_Scellage].NumberProcessed",
    cuve="[Cuve_Alimentation].FluidVolume/0.001[m3]",
    ordre="[Identifier_Poche].OrdreActif",
)
QUALITY = dict(
    ordre="this.obj.Ordre",
    format_ml="this.obj.FormatPoche",
    stabilisation="this.obj.Demarrage",
    usure="this.obj.UsureScellage",
    dose_ml="this.obj.Dose/0.000001[m3]",
    verdict="this.obj.Verdict",
)


def render(seed, options=None, duration_s=28800, observe=False, live=False):
    """Produit une copie autonome du modèle, avec remplacements strictement contrôlés."""
    o = options or {}
    s = MODEL.read_text(encoding="utf-8")
    keys = {
        "Simulation RunDuration { 8 h }": f"Simulation RunDuration {{ {duration_s} s }}",
        "Simulation RealTime { TRUE }": "Simulation RealTime { TRUE }" if live else "Simulation RealTime { FALSE }",
        "Simulation RealTimeFactor { 100 }": "Simulation RealTimeFactor { 20 }" if live else "Simulation RealTimeFactor { 100 }",
        "InterArrivee Mean { 12 s }": f"InterArrivee Mean {{ {o.get('arrival', 12)} s }}",
        "File_Logistique Priority { 1 }": f"File_Logistique Priority {{ {o.get('priority', 1)} }}",
        "{ Tampon500 10 } { Tampon1000 10 }": f"{{ Tampon500 {o.get('buffer', 10)} }} {{ Tampon1000 {o.get('buffer', 10)} }}",
        "File_Conditionnement MaxValidLength { 10 }": f"File_Conditionnement MaxValidLength {{ {o.get('buffer', 10)} }}",
        "File_Carton_1000 MaxValidLength { 10 }": f"File_Carton_1000 MaxValidLength {{ {o.get('buffer', 10)} }}",
    }
    if "orders" in o:
        keys["{367,411,389,402}"] = "{" + ",".join(map(str, o["orders"])) + "}"
        keys["{500,1000,500,1000}"] = "{" + ",".join(map(str, o["formats"])) + "}"
    if o.get("no_cartons_500"):
        keys["Commander_Cartons_500 NextComponent { File_Logistique }"] = "Commander_Cartons_500 NextComponent { File_Logistique }\nCommander_Cartons_500 MaxNumber { 0 }"
    if o.get("no_defects"):
        keys["Defaut_Scellage ProbabilityList { 0.985 0.015 }"] = "Defaut_Scellage ProbabilityList { 1 0 }"
        keys["this.obj.Verdict = abs(this.obj.Dose/this.obj.VolumeCible - 1) > 0.0198 ? 2 : (this.obj.Fuite == 1 ? 3 : 1)"] = "this.obj.Verdict = 1"
    for old, new in keys.items():
        # JaamSim peut ajouter des espaces en sauvegardant la disposition.
        pattern = re.escape(old).replace(r"\ ", r"[ 	]+")
        s, count = re.subn(pattern, lambda _: new, s)
        if count != 1:
            raise ValueError(f"Réglage introuvable ou ambigu : {old}")
    s += f"\nSimulation GlobalSubstreamSeed {{ {seed} }}\n"
    if observe:
        s += """
Define ExpressionLogger { Instantanes }
Define EntityLogger { Poches_Controle }
Instantanes Interval { 1 s }
Poches_Controle NextComponent { Tri_Qualite }
Mesurer_Qualite NextComponent { Poches_Controle }
"""
        for logger, columns in (("Instantanes", COLUMNS), ("Poches_Controle", QUALITY)):
            s += f"{logger} DataSource {{\n"
            s += "".join(f"  {{ '{exp}' }}\n" for exp in columns.values())
            s += "}\n"
    return s


def write_run(directory, seed, options=None, duration_s=28800, observe=False, live=False):
    directory.mkdir(parents=True, exist_ok=True)
    config = directory / "ligne.cfg"
    config.write_text(render(seed, options, duration_s, observe, live), encoding="utf-8")
    (directory / "parametres.json").write_text(json.dumps(
        dict(graine=seed, duree_s=duration_s, options=options or {}), indent=2
    ), encoding="utf-8")
    return config


def launch(config, jar):
    return subprocess.Popen(["java", "-jar", str(jar), str(config), "-h"], cwd=config.parent)


def result(directory):
    with (directory / "ligne.dat").open(encoding="utf-8", newline="") as stream:
        r = next(csv.DictReader(stream, delimiter="\t"))
        return {key: float(value) for key, value in r.items() if key and value}


def native_log(directory, name):
    return next(iter(sorted(directory.glob(f"*{name}*.log"))), None)


def cells(line):
    return [v.strip() for v in line.rstrip("\r\n").split("\t")]


def read_native(directory, name, columns):
    path = native_log(directory, name)
    if path:
        for line in path.read_text(encoding="utf-8").splitlines():
            row = cells(line)
            if len(row) >= len(columns):
                try:
                    float(row[0])
                except ValueError:
                    continue
                row[0] = str(round(float(row[0]) * 3600, 6))
                yield dict(zip(columns, row))


def export_datasets(directory, jar, groups):
    for group, seeds in groups.items():
        def rows():
            for seed in seeds:
                folder = directory / group / str(seed)
                config = write_run(folder, seed, observe=True)
                if launch(config, jar).wait(timeout=120):
                    raise RuntimeError(f"Simulation échouée : {folder}")
                yield seed, folder

        for seed, folder in rows():
            snapshot = list(read_native(folder, "Instantanes", ("t", *COLUMNS)))
            quality = list(read_native(folder, "Poches_Controle", ("t", "poche", *QUALITY)))
            if not snapshot or not quality:
                raise RuntimeError(f"Journal vide : {folder}")
            transitions = []
            for prev, current in zip(snapshot, snapshot[1:]):
                if current["scellage"] == "Breakdown" and prev["scellage"] != "Breakdown":
                    transitions.append(float(current["t"]))
            end = float(snapshot[-1]["t"])
            maintenance = [
                dict(t=r["t"], usure=r["usure"], vibration=r["vibration"],
                     panne_60s=int(any(float(r["t"]) < t <= float(r["t"]) + 60 for t in transitions)))
                for r in snapshot if float(r["t"]) <= end - 60 and r["scellage"] == "Working"
            ]
            for name, entries in (("qualite", quality), ("maintenance", maintenance)):
                if not entries:
                    raise RuntimeError(f"Jeu vide : {folder}/{name}")
                path = directory / group / (name + ".csv")
                first = not path.exists()
                with path.open("a", encoding="utf-8", newline="") as output:
                    writer = csv.DictWriter(output, fieldnames=["graine", *entries[0]])
                    if first:
                        writer.writeheader()
                    writer.writerows(dict(graine=seed, **entry) for entry in entries)


def compare(output, jar, seeds):
    values = defaultdict(list)
    for name in ("reference", "tampons", "cadence", "priorite_file"):
        for seed in seeds:
            folder = output / name / str(seed)
            config = write_run(folder, seed, PRESETS[name])
            if launch(config, jar).wait(timeout=120):
                raise RuntimeError(f"Simulation échouée : {name}/{seed}")
            row = result(folder)
            values[name].append({
                "graine": seed,
                "cartons": row["[Sortie_Expediee].NumberProcessed"],
                "poches": row["[Compter_Expedition].PochesExpediees"],
                "attente_reparation_s": row['[Panne_Scellage].StateTimes("WaitingForResources")/1[s]'],
                "trs": row["[Compter_Expedition].TRS"],
                "traversee_moyenne_s": row["[Compter_Expedition].TraverseeMoyenneSecondes"],
            })
    summary = {k: {"essais": v, "moyennes": {
        field: statistics.mean(r[field] for r in v) for field in v[0] if field != "graine"
    }} for k, v in values.items()}
    (output / "comparaison.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(output / "comparaison.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("commande", choices=("compare", "datasets"))
    parser.add_argument("--jar", type=Path, default=ROOT / "JaamSim2026-09.jar")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    args.jar = args.jar.resolve()
    args.output = args.output.resolve()
    if args.commande == "compare":
        compare(args.output, args.jar, range(1, 6))
    else:
        directory = args.output / "datasets"
        if directory.exists():
            parser.error("Le dossier datasets existe déjà. Choisis un nouveau chemin --output.")
        export_datasets(directory, args.jar, {"entrainement": range(1001, 1006), "evaluation": range(2001, 2004)})
