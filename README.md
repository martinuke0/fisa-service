# fisa-service

The client says it is not producing. Compare the month with the expected slice of the year and decide: call today, ask for the app screenshot, or leave it.

Thresholds are config. Winter months with a tiny expected yield are not treated as faults.

Stdlib only. Python 3.11+. No account, no server.

```bash
PYTHONPATH=src python -m fisa_service examples/sample.json
PYTHONPATH=src python -m unittest discover -s tests
```

Edit `config/default.json` for the firm. Do not fork the logic for each client.

Screening numbers only. Not a stamped design and not the AFM guide.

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
