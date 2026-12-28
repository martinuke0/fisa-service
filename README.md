# fisa-service

Compare one month of inverter kWh with the expected slice of the year and decide: call today, ask for the app screenshot, or leave it.

## Pe scurt

Clientul spune că panourile nu produc.
Pui luna, puterea instalată și kWh citiți în invertor.
Programul compară luna asta cu bucata care i se cuvine din anul discutat la vânzare.
Dacă invertorul e oprit, sau nu a făcut nimic într-o lună în care trebuia să producă, suni azi.
Dacă luna e oricum atât de mică încât nu poți judeca, nu îi spui că s-a stricat.
Dacă e mult prea puțin, cauți umbră nouă, un string căzut sau praf gros.
Dacă e mult prea mult, ceri poza din aplicație: poate sunt două luni la un loc.
Dacă e în grafic, nu te urci în mașină.
Pragurile le schimbi într-un fișier, nu faci alt program pentru fiecare firmă.

## Cum îl arăți

```bash
PYTHONPATH=src python3 -m fisa_service examples/sample.json
```

Îi dai iunie, 5.5 kWp, 1300 kWh/kWp, 620 kWh citiți, invertor pornit.
Îți răspunde banda `nu`, așteptat 915: „A făcut 620 kWh, așteptat cam 915. Umbră nouă, un string, sau praf gros.”
Firma schimbă pragurile și cotele lunilor în `config/default.json`.

## Problem

A client says the plant is not producing. One monthly total is a bad reason to drive across the county: January is supposed to be small, July is not. Calling every time wastes the trip. Ignoring a dead inverter loses the client.

## What you get

A JSON verdict for one plant and one month:

- `band` is `nu` (call today), `whatsapp` (ask for the app screenshot), or `mergi` (leave it, the month is on the curve).
- `expected_kwh` is the discussion figure for that month, rounded.
- `title` and `line` are short Romanian text you can read back on the phone.

The expected figure is `kwp × specific_yield ×` that month's share of the year. Thresholds live in config, not in the code. Do not fork the logic for each client.

## Run

From the repo root:

```bash
PYTHONPATH=src python3 -m fisa_service examples/sample.json
PYTHONPATH=src python3 -m unittest discover -s tests -v
make test
make run
```

After install, the command is `fisa-service`. With no file, it reads JSON from stdin. Pass another thresholds file with `--config`.

```bash
fisa-service examples/sample.json
fisa-service examples/sample.json --config config/default.json
cat examples/sample.json | fisa-service
```

## Configure

There is one config file, `config/default.json`. Lookup order:

1. The file you passed with `--config`.
2. `./config/default.json` (the working directory).
3. `config/default.json` next to the source tree.

Every key:

- `low_ratio` — if actual ÷ expected is **below** this number (default `0.7`), the month is under the discussion curve. Band `nu`. Call. Think new shade, a string down, or heavy dust.
- `high_ratio` — if actual ÷ expected is **above** this number (default `1.35`), the figure looks like two months stacked, or the wrong period. Band `whatsapp`. Ask them to check the dates in the app.
- `quiet_kwh` — if the **expected** kWh for the month is below this (default `20`), the month is too small to call a fault. Band `whatsapp`. A tiny winter expectation is not a broken plant. This is about the size of the expectation, not the name of the month.
- `offline_kwh` — used with the `online` flag. If `online` is `false`, band `nu`: call today and check the AC breaker, the dongle's internet, and whether a protection tripped. The same call happens when `online` is `true` but `actual_kwh` is `0` and the expected kWh is **above** `offline_kwh` (default `40`): the month should have produced something and it produced nothing.
- `months` — twelve objects, January through December, in that order. Month `1` uses the first, month `12` the last. The input field `month` is an integer from 1 to 12. Anything else is rejected.
  - `months[].id` — a short label (`ian`, `feb`, …). It is not read by the decision; it tells a person which row is which.
  - `months[].share` — that month's fraction of the yearly specific yield. The twelve shares in the default file add up to 1. Expected kWh = `kwp * specific_yield * share`.

Checked in this order: offline, then quiet, then low, then high. Between `low_ratio` and `high_ratio`, the band is `mergi`.

Input object. All five fields are required. Bad input prints `{"error":"..."}` on stderr and exits 2. No traceback.

- `kwp` — number. Installed DC power.
- `specific_yield` — number. Yearly kWh per kWp used in the sales conversation, not a new simulation.
- `month` — integer from 1 to 12.
- `actual_kwh` — number. Energy the inverter recorded for that month.
- `online` — `true` or `false`. Not a string.

## Example

Input `examples/sample.json`:

```json
{
  "kwp": 5.5,
  "specific_yield": 1300,
  "month": 6,
  "actual_kwh": 620,
  "online": true
}
```

June's share in the default config is `0.128`, so the expected energy is `5.5 × 1300 × 0.128` = 915.2 kWh, shown rounded as 915. 620 is under `low_ratio` (`0.7`), so the band is `nu`.

Real output, saved at `examples/sample.out.json`:

```json
{
  "band": "nu",
  "expected_kwh": 915,
  "title": "Sub producția de discuție",
  "line": "A făcut 620 kWh, așteptat cam 915. Umbră nouă, un string, sau praf gros."
}
```

## Deploy

Deploying for a paying client needs a commercial license; evaluation and private edits are free. See LICENSE.

Run these from the repo root. The data file is the month you want to judge (a JSON object). The tool only reads it. Mount it read-only. Client data is not written into the image.

### venv

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install .
fisa-service examples/sample.json --config config/default.json
```

`pip install .` does not hide the config inside the command. Stay in the repo root, or pass `--config` with the firm's file. Copy `config/default.json`, edit the thresholds, point `--config` at the copy. Do not fork the program per client.

### Docker

```bash
docker build -t fisa-service .
docker run --rm \
  -v "$PWD/examples/sample.json:/data/sample.json:ro" \
  fisa-service /data/sample.json
```

The image is `python:3.12-slim`. The entrypoint is `fisa-service`. The working directory is `/app`, which already contains `config/default.json`, so the command above uses the built-in thresholds.

Mount the firm's own thresholds, and the month you are judging, when you do not want the defaults:

```bash
docker run --rm \
  -v "$PWD/plant-june.json:/data/sample.json:ro" \
  -v "$PWD/config/default.json:/data/default.json:ro" \
  fisa-service --config /data/default.json /data/sample.json
```

Stdout is the verdict. The container keeps nothing.

## Exit codes

- `0` — ok. The verdict is on stdout.
- `2` — bad input: missing field, month outside 1–12, a value of the wrong kind, invalid JSON, unreadable file, or a missing config. stderr is one JSON object, `{"error":"..."}`. No traceback.

## What this is not

Screening numbers for a phone call. Not a stamped electrical design, not a yield simulation, and not the AFM guide. It does not log into the inverter and it does not open a ticket. Edit the config; do not fork the logic.

## Suită

https://github.com/martinuke0/fisa-apel
https://github.com/martinuke0/fisa-oferta
https://github.com/martinuke0/fisa-baterie
https://github.com/martinuke0/fisa-dosar
https://github.com/martinuke0/fisa-compat
https://github.com/martinuke0/fisa-teren
https://github.com/martinuke0/fisa-an
https://github.com/martinuke0/fisa-mesaj
https://github.com/martinuke0/fisa-service
https://github.com/martinuke0/fisa-lucrari
