"""Vinyetes del guió gràfic de la història."""


def storyboard():
    vignettes = (
        ("Context global", "Estableix la diferència inicial de cancel·lació entre els hotels.",
         '<div>Urbà<b>42,2 %</b></div><div>Complex<b>28,1 %</b></div>'),
        ("Antelació", "Justifica per què s’obre el tram de 181 dies o més.",
         '<div>0–7 dies<b>5,9 punts</b></div><div>181 dies o més<b>22,5 punts</b></div>'),
        ("Segment", "En les reserves fetes amb 181 dies o més d’antelació, l’urbà té la taxa més alta en grups (83,0 % davant del 43,6 % del complex). En agències en línia, la taxa és més alta al complex (56,7 % davant del 52,0 % de l’urbà).",
         '<div class="mini-parella"><strong>Grups</strong><div class="mini-barres">'
         '<div class="mini-barra mini-urbana mini-83"><span>Urbà</span><i></i></div>'
         '<div class="mini-barra mini-complex mini-44"><span>Complex</span><i></i></div></div></div>'
         '<div class="mini-parella"><strong>Agències en línia</strong><div class="mini-barres">'
         '<div class="mini-barra mini-urbana mini-52"><span>Urbà</span><i></i></div>'
         '<div class="mini-barra mini-complex mini-57"><span>Complex</span><i></i></div></div></div>'),
        ("Conclusió", "La bretxa canvia segons l’antelació i el segment comercial.",
         '<div class="mini-conclusio"><b>Mira l’antelació i el segment</b>'
         '<span>En reserves fetes amb 181 dies o més, l’hotel urbà té més cancel·lacions que el complex en grups '
         '(83,0 % davant de 43,6 %). En agències en línia, la taxa és més alta al complex '
         '(56,7 % davant de 52,0 % a l’urbà).</span></div>'),
    )
    cards = "".join(
        f'<li><h3>{title}</h3><div class="mini-guio" aria-hidden="true">{sketch}</div><p>{purpose}</p></li>'
        for title, purpose, sketch in vignettes
    )
    return (
        f'<ol class="vinyetes-guio">{cards}</ol>'
        '<p>Python permet reutilitzar els càlculs verificats a Exploració, Plotly mostra les taxes i els seus '
        'denominadors, i el web estàtic permet llegir la història de dalt a baix i enllaçar amb l’evidència.</p>'
    )
