# PAC 3 · Web de storytelling

Documentació de l’esquelet del projecte. Entrada per a Codex a [AGENTS.md](AGENTS.md), disseny a [ARCHITECTURE.md](ARCHITECTURE.md) i fase actual a [docs/ESTAT.md](docs/ESTAT.md).

## Previsualització local

Executa aquestes ordres des de la carpeta PAC3.

```text
python -m scripts.build
python -m scripts.check
python -m http.server 8000 --bind 127.0.0.1 --directory dist
```

Obre http://127.0.0.1:8000. Cal Python 3.10 o superior. El generador llegeix `inputs/hotel_bookings.csv` i desa a `dist/` les tres pàgines i les dades agregades dels gràfics. Els recursos de visualització se serveixen localment. La comprovació de lliurament, `python -m scripts.check --release`, detecta el marcador `data-scaffold` a les pàgines pendents de completar.
