# AGENTS.md · PAC 3

Aquest projecte és una web acadèmica en català sobre les reserves de dos hotels. En aquesta fase es construeix l’esquelet. El punt d’entrada per al treball és [docs/ESTAT.md](docs/ESTAT.md).

- Llegeix [ARCHITECTURE.md](ARCHITECTURE.md) abans de canviar rutes, dependències o el flux de dades.
- Consulta [docs/PAC.md](docs/PAC.md) quan canviï la cobertura de l’enunciat i [docs/HARNESS.md](docs/HARNESS.md) per verificar la feina.
- Mantén separades l’exploració original en R, l’anàlisi reproduïble en Python i la renderització. La web consumeix resultats agregats.
- Preserva la cronologia de les preguntes, hipòtesis i decisions. Explicita mostres, filtres, denominadors i limitacions. Les figures i el text han de compartir les mateixes dades.
- Mantén les tres rutes accessibles amb enllaços relatius i text en català. Dona una alternativa textual a les figures que comuniquen una troballa.
- Treballa en la fase demanada. Actualitza l’estat amb verificacions reals i punts oberts. La selecció narrativa i la reflexió final són de l’estudiant.
- Quan les ordres estiguin implementades, executa `python -m scripts.build` i `python -m scripts.check` amb els canvis del web. Guarda les fonts originals a `inputs/` per usar-les localment.
