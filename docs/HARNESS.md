# Harness de desenvolupament i verificació

## Bucle de treball

1. Llegeix `docs/ESTAT.md` i delimita la fase. Fixa una pregunta o secció que es pugui revisar.
2. Implementa un canvi i conserva la font de l’evidència. Si varia una interpretació, anota el resultat que ha motivat el canvi.
3. Quan les ordres estiguin implementades, executa `python -m scripts.build` i `python -m scripts.check`. Obre les tres rutes amb `python -m http.server 8000 --bind 127.0.0.1 --directory dist` quan canviï la navegació o una figura.
4. Actualitza el registre d’estat amb el canvi, les comprovacions i els punts oberts.

## Verificacions per fase

| Fase | Comprovacions |
| --- | --- |
| Esquelet | Generació, rutes, navegació completa, fragments interns, idioma i un H1 per pàgina. Implementar aquestes comprovacions a `scripts/check.py`. |
| Dades i exploració | Validar columnes, valors absents, mostres abans i després dels filtres, dates, n per grup i denominadors. Contrastar amb la sortida d’R els recomptes clau i justificar els desacords. |
| Història | Verificar que taules, text i tooltips consumeixen el mateix agregat. Revisar l’estat inicial, la navegació per teclat, la lectura en mòbil, l’alternativa textual i el sentit de la interacció. |
| Lliurament | Executar `python -m scripts.check --release`, revisar totes les files de `docs/PAC.md` i provar la publicació en incògnit i sota el prefix de GitHub Pages. Verificar durada i mida del vídeo, i URL exacta del PDF o TXT. |

La validació de mètriques, accessibilitat i lliurament es concreta quan existeixen dades, contingut i una web publicada. Utilitzar `data-scaffold` per identificar les pàgines d’esquelet i retirar-lo quan tinguin el contingut revisat. La verificació de lliurament detectarà aquest marcador.
