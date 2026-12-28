import json
from pathlib import Path


def load_config(explicit=None):
    candidates = []
    if explicit:
        candidates.append(Path(explicit))
    candidates.append(Path.cwd() / "config" / "default.json")
    candidates.append(Path(__file__).resolve().parents[2] / "config" / "default.json")
    for path in candidates:
        if path.is_file():
            return json.loads(path.read_text(encoding="utf-8"))
    raise SystemExit("Lipsește config/default.json")

def run(data, config):
    months = config["months"]
    index = int(data.get("month") or 1) - 1
    share = months[index]["share"] if 0 <= index < len(months) else 0.08
    expected = float(data["kwp"]) * float(data["specific_yield"]) * share
    actual = float(data.get("actual_kwh") or 0)
    if not data.get("online", True) or (actual == 0 and expected > config["offline_kwh"]):
        return {"band": "nu", "expected_kwh": round(expected), "title": "Invertorul nu produce", "line": "Sună azi. Verifică breaker-ul de AC, internetul dongle-ului și dacă a sărit o protecție."}
    if expected < config["quiet_kwh"]:
        return {"band": "whatsapp", "expected_kwh": round(expected), "title": "Lună slabă, greu de judecat", "line": f"Așteptat cam {round(expected)} kWh. Iarna o abatere nu înseamnă defect."}
    ratio = actual / expected if expected else 1
    if ratio < config["low_ratio"]:
        return {"band": "nu", "expected_kwh": round(expected), "title": "Sub producția de discuție", "line": f"A făcut {round(actual)} kWh, așteptat cam {round(expected)}. Umbră nouă, un string, sau praf gros."}
    if ratio > config["high_ratio"]:
        return {"band": "whatsapp", "expected_kwh": round(expected), "title": "Cifra pare din două luni", "line": f"E mult peste curba lunii ({round(expected)} kWh). Verifică perioada."}
    return {"band": "mergi", "expected_kwh": round(expected), "title": "E în grafic", "line": f"{round(actual)} kWh față de cam {round(expected)} așteptați. Nu ai de ce să te deplasezi."}
