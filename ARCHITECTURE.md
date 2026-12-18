# Arquitectura · PAC 3

## Navegació pública

| Pestanya | Ruta | Contingut previst |
| --- | --- | --- |
| Història | `index.html` | Context i públic, Big Idea, evidència en seqüència i conclusió. És la pàgina d’entrada i la URL de lliurament. |
| Exploració | `exploracio/index.html` | Preguntes i expectatives inicials, recorregut d’exploració en R, contrast de les tres hipòtesis i taula de troballes i selecció. |
| Mètode i procés | `metode/index.html` | Fonts i cobertura, preparació de dades, storyboard, decisions i revisions, ús d’IA, limitacions i referències. |

Les pestanyes són pàgines amb URL pròpia, navegació HTML comuna i enllaços relatius per funcionar sota el prefix d’un repositori a GitHub Pages. Història enllaça amb l’evidència detallada de l’Exploració. Exploració enllaça amb el mètode i dona accés a la història principal.

## Capes i flux

1. **Fonts locals.** `inputs/` conté el CSV, el guió i la sortida d’R, l’enunciat i els articles. La compilació parteix del CSV d’aquesta carpeta.
2. **Anàlisi en Python.** `src/analysis/` prepara les mostres, mètriques i taules agregades de l’Exploració. L’evidència d’R serveix de control. Cada comparació documenta població, agrupació, unitat i denominador.
3. **Contingut.** `content/` vincula les xifres i el text de l’Exploració a les mateixes taules agregades. Les conclusions apunten a una taula o figura reproduïble.
4. **Presentació.** Python genera l’HTML amb les taules i les especificacions de les figures. El navegador dibuixa els gràfics amb el paquet cartesià de Plotly.js 3.3.0, servit des de `dist/assets/`. Aquest paquet incorpora el mapa de calor de cancel·lació. El CSV, la sortida d’R i els materials acadèmics queden fora de la web pública.
5. **Publicació.** La sortida serà `dist/`. Quan arribi la fase de lliurament, publicarem aquesta sortida i provarem la URL arrel del projecte en incògnit.

## Decisions tècniques de l’esquelet

- Tres pàgines HTML generades amb Python 3 i una navegació compartida. La generació i l’anàlisi fan servir la biblioteca estàndard de Python.
- `scripts/build.py` serà el punt d’entrada i declararà les rutes i els encapçalaments. `scripts/check.py` verificarà la sortida. El marcatge inicial serà mínim.
- Les futures figures tindran un identificador estable, l’objectiu del gràfic, unitat, població i alternativa textual. Reservem un espai a la història per a la comprovació per període. Definirem la interacció quan hàgim validat l’evidència i el storyboard.
- La traçabilitat és font → mostra → taula agregada → figura → afirmació. Una sola agregació alimenta tant el gràfic com la taula o el text que n’exposa les xifres.
