# Enunciat de la PAC 3
## Analítica visual, data storytelling i presentació de resultats
En aquesta activitat treballareu el procés de creació d'una narrativa visual basada en dades, des de l'exploració inicial fins a la presentació d'una història mitjançant tècniques de visualització.

L'objectiu no és únicament crear gràfics, sinó aprendre a formular preguntes, identificar troballes rellevants (troballa, de l'anglès insight), contrastar-les amb les dades i transformar-les en una història visual comprensible i ben fonamentada.

L'activitat s'organitza en tres components relacionats entre si:

Analítica visual: explorar les dades, identificar patrons i detectar possibles troballes rellevants.

Visualització de tipus storytelling: seleccionar i desenvolupar una història a partir dels resultats de l'exploració.

Vídeo de presentació: explicar la visualització creada i justificar les principals decisions analítiques, narratives i visuals.

Durant el desenvolupament de l'activitat podreu utilitzar eines d'intel·ligència artificial generativa com a suport a l'aprenentatge i a l'anàlisi, seguint les condicions indicades al final de l'enunciat. El seu ús és opcional i no substitueix el treball d'interpretació i de presa de decisions que heu de dur a terme.

A més del resultat final, es valorarà el procés seguit per arribar-hi: com heu formulat les preguntes, contrastat les troballes, considerat alternatives i pres les decisions que donen forma a la vostra història.

## Component 1. Analítica visual
### 1.1. Exploració del conjunt de dades
El primer pas consisteix a analitzar el conjunt de dades proposat mitjançant tècniques d'analítica visual.

L'objectiu és conèixer la naturalesa de les dades, detectar possibles problemes de qualitat i explorar relacions, diferències i patrons que puguin resultar interessants per construir posteriorment una visualització narrativa.

Per fer-ho, utilitzareu un notebook interactiu en R que us guiarà a través de diferents operacions d'exploració, anàlisi i representació gràfica.

El notebook inclou exemples, explicacions i preguntes que us ajudaran a interpretar els resultats. Algunes operacions poden requerir conceptes o funcions d'R que no hàgiu treballat anteriorment. Podeu consultar documentació o utilitzar eines d'IA generativa per comprendre'n el funcionament, sempre que reviseu i interpreteu els resultats obtinguts.

### 1.2. Preparació de l'entorn i execució del notebook
Heu d'instal·lar R i RStudio Desktop, en aquest ordre. Podeu trobar les instruccions d'instal·lació a la pàgina d'RStudioLinks to an external site..

A continuació, descarregueu els fitxers següents i deseu-los en una mateixa carpeta:

hotel_bookings.csvDownload hotel_bookings.csv: conjunt de dades que utilitzareu en l'activitat.

hotel_bookings.RDownload hotel_bookings.R: notebook interactiu en R per dur a terme l'exploració i l'anàlisi visual.

Abans de començar, us recomanem llegir l'article original sobre el conjunt de dadesDownload article original sobre el conjunt de dades. Us ajudarà a comprendre les variables i les característiques de les reserves registrades en dos hotels de Portugal, un situat a Lisboa i l'altre a l'Algarve.

Aquest conjunt de dades s'ha utilitzat en diferents treballs d'anàlisi i visualització, per exemple, per estudiar les cancel·lacions de reserves o desenvolupar quadres de comandament. Podeu consultar aquest article sobre visualització de les dades hoteleresDownload article sobre visualització de les dades hoteleres com a referència.

Abans de dur a terme l'anàlisi en profunditat i de consultar la IA sobre possibles troballes, formuleu pel vostre compte almenys tres preguntes que us agradaria respondre amb les dades. Si teniu alguna expectativa o hipòtesi inicial, anoteu-la breument per poder-la contrastar durant l'exploració.

Per executar el notebook, obriu el fitxer .R des d'RStudio. Instal·leu els paquets necessaris seguint les instruccions del programa i executeu les instruccions del notebook utilitzant les opcions d'execució disponibles a RStudio.

Llegiu detingudament les explicacions, observeu els resultats i procureu comprendre què aporta cada anàlisi. També podeu ampliar l'exploració amb preguntes pròpies o aprofundir en les variables que considereu més interessants.

Els fitxers de referència de l'activitat, excepte el notebook .R, també estan disponibles al repositori GitLab de l'assignaturaLinks to an external site..

### 1.3. De l'exploració als possibles troballes (de l'anglès insight)
Un cop executat el notebook i compreses les principals característiques de les dades, el pas següent consisteix a identificar quins resultats podrien donar lloc a una història interessant.

Per fer-ho:

Reviseu les preguntes analítiques inicials. Què heu descobert sobre les reserves? Han aparegut noves preguntes durant l'exploració? Quines diferències, relacions o comportaments podrien resultar rellevants?

Identifiqueu dos o tres possibles troballes. Poden ser diferències entre grups, tendències, patrons, valors atípics o altres relacions que hagin aparegut durant l'exploració.

Contrasteu les troballes. Per a cada possible troballes, identifiqueu quin gràfic, indicador, càlcul o comparació el sustenta. Comproveu també si hi ha limitacions o interpretacions alternatives.

Reviseu les vostres interpretacions inicials. Valoreu si els resultats obtinguts confirmen, matisen o contradiuen les expectatives que teníeu en començar l'activitat.

És important distingir entre observar un resultat i interpretar-lo. Per exemple, detectar una diferència entre els valors mitjans de dos grups és una observació. Comprendre'n la magnitud, comprovar si es manté en diferents segments i valorar-ne la rellevància permet avançar cap a una possible troballa.

Per organitzar aquest procés, incorporeu al vostre notebook una taula senzilla que reculli les principals troballes identificades, seguint aquesta estructura:

| Possible troballa | Evidència que el sustenta | Limitacions o interpretacions alternatives | Decisió i justificació |
| --- | --- | --- | --- |
| Troballa 1 |  |  |  |
| Troballa 2 |  |  |  |
| Troballa 3 (opcional) |  |  |  |
Aquesta taula us ajudarà a comparar les troballes, valorar-ne la rellevància i decidir quina pot donar lloc a una història més ben fonamentada.

No tots els patrons identificats s'han de convertir en una història. L'objectiu és seleccionar aquells que aportin una interpretació interessant i que es puguin justificar amb les dades disponibles.

#### Ús de la IA en aquesta fase

Podeu utilitzar la IA generativa com a assistent tècnic per comprendre el codi R, interpretar el resultat d'una funció o resoldre dubtes sobre les anàlisis efectuades.

També podeu utilitzar-la per explorar preguntes o contrastar interpretacions. Per exemple:

Quina informació proporciona el gràfic generat per ggbetweenstats i com el puc interpretar?

Si observo diferències en la tarifa diària mitjana entre hotels urbans i complexos turístics, quines altres variables hauria d'analitzar abans d'extreure conclusions?

Quines explicacions alternatives podria tenir el patró que he identificat?

Quines altres comparacions podria fer per comprovar si aquest resultat es manté?

Quines evidències podrien qüestionar la meva interpretació inicial?

La IA us pot ajudar a formular preguntes, però les respostes s'han de verificar mitjançant l'anàlisi del conjunt de dades. No heu d'assumir que una interpretació generada per una eina és correcta sense haver-la contrastat.

Les troballes d'aquesta fase seran el punt de partida del component següent.

## Component 2. Visualització de tipus storytelling
En aquest component transformareu els resultats de l'analítica visual en una història basada en dades.

El punt de partida ha de ser una de les troballes o de les possibles troballes identificades en el component anterior. No es tracta d'agrupar gràfics de manera aïllada, sinó de seleccionar i organitzar les evidències necessàries per comunicar una idea rellevant a un públic determinat.

### 2.1. Selecció de les troballes rellevants i definició de la idea principal
Reviseu les possibles troballes identificades durant l'exploració i seleccioneu el que considereu més interessant per desenvolupar una narrativa visual.

Abans de començar el disseny, responeu breument a aquestes preguntes:

Què heu descobert o quin patró voleu explicar?

Quines dades o resultats sustenten la vostra interpretació?

Per què pot resultar rellevant o interessant?

A qui voleu adreçar la visualització?

Per què heu seleccionat aquesta troballa rellevant en lloc d'altras troballes identificades durant l'exploració?

A partir d'aquestes respostes, formuleu la idea principal o Big Idea de la vostra història en una frase.

Aquesta idea ha de resumir què voleu comunicar i per què és rellevant. Us servirà de referència per decidir quina informació incloure, quins gràfics utilitzar i com organitzar la narrativa.

La idea principal pot evolucionar durant el desenvolupament si trobeu noves evidències o detecteu que alguna interpretació inicial no està prou fonamentada.

Conserveu la formulació inicial de la vostra Big Idea i, si la modifiqueu durant el desenvolupament de l'activitat, anoteu breument què us ha portat a fer aquest canvi.

### 2.2. Contextualització i guió gràfic
#### Objectiu i públic

Definiu l'objectiu de comunicació i el públic al qual s'adreça la visualització. Tingueu en compte els seus possibles coneixements previs, els seus interessos i el context en què es presentaran els resultats.

#### Storyboarding

Elaboreu un guió gràfic que representi com es desenvoluparà la història.

Organitzeu la informació en una seqüència comprensible, seleccionant els gràfics, els textos i els elements interactius que permetin explicar progressivament la idea principal.

La seqüència ha de respondre a una lògica narrativa: presentar el context, desenvolupar les troballes i arribar a una conclusió sustentada en les dades.

### 2.3. Selecció d'eines
Podeu utilitzar eines com Flourish Studio o Infogram per crear visualitzacions sense necessitat de programar, o biblioteques de JavaScript i eines de desenvolupament web per construir experiències més personalitzades.

També podeu utilitzar altres eines, gratuïtes o comercials, que s'adaptin a la vostra proposta.

Recordeu que l'elecció d'una eina ha de respondre a les necessitats de la visualització. L'important no és utilitzar la tecnologia més complexa, sinó escollir la solució que permeti comunicar millor la història.

### 2.4. Disseny i desenvolupament de la visualització
#### Narrativa visual

Organitzeu la història seguint una estructura coherent. Podeu utilitzar una seqüència d'introducció, desenvolupament i conclusió, o qualsevol altra estructura que sigui adequada per al contingut.

La narrativa ha d'ajudar l'usuari a comprendre progressivament les troballes i la seva rellevància, sense forçar interpretacions que les dades no permeten sostenir.

#### Selecció de gràfics

Escolliu les representacions visuals més adequades per a cada pregunta o relació entre variables.

Apliqueu els principis treballats en les activitats anteriors, prestant atenció a la precisió, la claredat i la correspondència entre les dades i la seva representació gràfica.

#### Disseny visual

Utilitzeu els colors, les tipografies, la composició i la jerarquia visual per facilitar la comprensió i destacar la informació important.

Eviteu incorporar elements visuals que no aportin valor a la comunicació.

#### Interactivitat i navegació

Si la vostra proposta incorpora elements interactius, assegureu-vos que permeten explorar la informació o comprendre millor la història.

La interactivitat ha de tenir una funció clara i no ha d'esdevenir un element merament decoratiu.

#### Revisió i validació

Abans de finalitzar, reviseu que els gràfics representin correctament les dades, que les conclusions estiguin justificades i que hi hagi coherència entre els resultats analítics, la idea principal i la narrativa.

### 2.5. Ús de la IA com a suport al storytelling
En aquesta fase també podeu utilitzar eines d'IA generativa per explorar alternatives narratives, revisar la claredat de les explicacions o considerar diferents maneres de presentar una troballa.

Per exemple:

Quina estructura narrativa em podria ajudar a explicar aquesta troballa a un públic no especialitzat?

Quines altres interpretacions hauria de comprovar abans de convertir aquest resultat en el missatge principal?

Quin tipus de gràfic permetria comparar aquestes variables amb més claredat?

Quina informació podria faltar perquè un usuari comprengui correctament la conclusió?

Quins aspectes de la meva narrativa podrien resultar poc clars o insuficientment fonamentats?

Aquestes consultes s'han d'utilitzar com a suport per reflexionar i millorar la vostra proposta.

La selecció de troballes rellevants, les decisions de disseny, la construcció de la narrativa i les conclusions finals són responsabilitat de l'estudiant.

No es tracta de demanar a la IA que construeixi la història completa, sinó d'utilitzar-la, quan sigui útil, per explorar alternatives, identificar possibles limitacions i revisar les decisions pròpies.

## Component 3. Vídeo de presentació
L'activitat finalitzarà amb un vídeo en què presentareu la visualització creada i explicareu les principals decisions preses durant el desenvolupament.

El vídeo ha de tenir una durada d'entre 4 i 6 minuts.

### 3.1. Guió i estructura
Prepareu un guió que permeti explicar el projecte de manera clara i ordenada.

El vídeo haurà d'incloure els aspectes següents:

#### Introducció

Presenteu el títol, l'objectiu i el context de la visualització.

#### Dades i analítica visual

Descriviu breument el conjunt de dades utilitzat i expliqueu quins resultats de l'exploració us han portat a seleccionar la història que voleu explicar.

Indiqueu quin és l atroballa principal, quines evidències el sustenten i per què l'heu seleccionat en lloc d'altres possibles troballes.

#### Eines utilitzades

Expliqueu quines eines heu utilitzat per crear la visualització i per què les heu seleccionat.

#### Demostració

Mostreu la visualització i guieu l'espectador per la seva estructura, navegació i, si n'incorpora, els elements interactius.

#### Decisions de disseny

Justifiqueu breument la selecció dels gràfics, colors, tipografies i altres elements visuals rellevants per a la comunicació.

#### Conclusions i reflexió sobre el procés

Expliqueu què aporta la vostra visualització a la comprensió del tema, quines són les principals conclusions i, quan correspongui, quines limitacions presenten les dades o l'anàlisi.

A més, incorporeu una breu reflexió sobre el procés seguit, tenint en compte les preguntes següents:

Com ha evolucionat la vostra interpretació de les dades des de l'inici de l'activitat?

Quines troballes o interpretacions heu descartat o revisat i per què?

Quina decisió analítica o narrativa ha estat la més rellevant o difícil durant el procés?

Si heu utilitzat IA generativa, en què us ha ajudat i quines aportacions heu hagut de qüestionar, modificar o descartar?

No cal respondre aquestes preguntes individualment. Podeu integrar-les de manera natural en la vostra presentació, seleccionant els aspectes que expliquin millor el vostre procés de treball.

### 3.2. Enregistrament i revisió
Procureu que l'àudio i la imatge tinguin una qualitat adequada i que el ritme de la presentació en faciliti la comprensió.

Reviseu que el vídeo respecti la durada establerta i que permeti comprendre la relació entre les dades analitzades, la història desenvolupada i les decisions visuals.

El vídeo ha d'estar elaborat i presentat per l'estudiant. No està permès generar el vídeo ni fer-ne la locució mitjançant eines d'IA generativa.

#### Rúbrica del vídeo
L'avaluació tindrà en compte tant la qualitat de la visualització presentada com la capacitat de l'estudiant per explicar i justificar el procés d'anàlisi, interpretació i construcció narrativa.

| Criteri d'avaluació | Pes |
| --- | --- |
| Títol, objectiu i descripció de la visualització creada. | 5 % |
| Presentació del conjunt de dades i dels resultats de l'analítica visual que motiven la història. Identificació, selecció i validació de la troballa principal i de les evidències que el sustenten. | 30 % |
| Eina utilitzada per crear la visualització i funcionalitats emprades. | 5 % |
| Presentació de l'estructura, la navegació i el funcionament de la visualització, incloent-hi animacions o elements interactius quan escaigui. | 10 % |
| Anàlisi i justificació dels elements visuals utilitzats: gràfics, interactivitat, colors, tipografies i textos. | 20 % |
| Reflexió crítica sobre el procés seguit, evolució de les interpretacions, coherència de la narrativa i de les conclusions, limitacions i aportació de la visualització al públic destinatari. | 25 % |
| Respecte de la durada prevista, ritme i adequació dels continguts. | 5 % |
| Total | 100 % |
Es valorarà especialment que hi hagi coherència entre l'anàlisi de les dades, la troballa rellevant seleccionada, la narrativa construïda i les decisions de visualització.

L'execució correcta del notebook o la qualitat estètica dels gràfics no són suficients, per si soles, per demostrar que les dades s'han comprès i interpretat correctament.

Es valorarà la capacitat per justificar les decisions preses, considerar interpretacions alternatives i reflexionar críticament sobre el procés de treball, independentment de si s'han utilitzat eines d'intel·ligència artificial generativa.
