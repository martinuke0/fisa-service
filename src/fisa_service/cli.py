import json
import sys
from pathlib import Path

from fisa_service.core import load_config, run

REQUIRED = ("kwp", "specific_yield", "month", "actual_kwh", "online")


def fail(message: str) -> int:
    json.dump({"error": message}, sys.stderr, ensure_ascii=False)
    sys.stderr.write("\n")
    return 2


def validate(payload):
    if not isinstance(payload, dict):
        return "Intrarea trebuie să fie un obiect JSON"
    missing = [key for key in REQUIRED if key not in payload]
    if missing:
        return "Lipsesc câmpurile: " + ", ".join(missing)
    if isinstance(payload["kwp"], bool) or not isinstance(payload["kwp"], (int, float)):
        return "kwp trebuie să fie un număr"
    if isinstance(payload["specific_yield"], bool) or not isinstance(payload["specific_yield"], (int, float)):
        return "specific_yield trebuie să fie un număr"
    if isinstance(payload["actual_kwh"], bool) or not isinstance(payload["actual_kwh"], (int, float)):
        return "actual_kwh trebuie să fie un număr"
    month = payload["month"]
    if isinstance(month, bool) or not isinstance(month, int) or not 1 <= month <= 12:
        return "month trebuie să fie între 1 și 12"
    if not isinstance(payload["online"], bool):
        return "online trebuie să fie true sau false"
    return None


def main(argv=None) -> int:
    import argparse

    parser = argparse.ArgumentParser(prog="fisa-service")
    parser.add_argument("input", nargs="?", default="-")
    parser.add_argument("--config")
    args = parser.parse_args(argv)
    try:
        if args.input == "-":
            raw = sys.stdin.read()
        else:
            raw = Path(args.input).read_text(encoding="utf-8")
    except OSError as exc:
        return fail(f"Nu pot citi fișierul: {exc.strerror or exc}")
    except UnicodeError:
        return fail("Fișierul nu este text UTF-8")
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError:
        return fail("JSON invalid")
    message = validate(payload)
    if message:
        return fail(message)
    try:
        result = run(payload, load_config(args.config))
    except json.JSONDecodeError:
        return fail("Config-ul nu este JSON valid")
    except SystemExit as exc:
        text = exc.code if isinstance(exc.code, str) and exc.code else "Lipsește config/default.json"
        return fail(str(text))
    except (KeyError, TypeError, ValueError, IndexError) as exc:
        return fail(f"Date sau config nevalide: {exc}")
    json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
