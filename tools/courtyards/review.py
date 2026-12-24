"""Index the two unmodified sets of Play Mode PNGs in an offline comparison."""
from pathlib import Path
import argparse
import json
import re
import struct

HERE=Path(__file__).resolve().parent
UNITY=HERE.parents[1]/'Unity/Frunze'
VIEWS=[
    ('ilyinskaya','Ильинская, 30','Площадка со стороны скамейки'),
    ('tower','Ильинская, 30','Игровая башня и сетка'),
    ('slide','Ильинская, 30','Горка и нижняя часть спуска'),
    ('swings','Ильинская, 30','Подвесы, сиденья и резиновая плитка'),
    ('bench','Ильинская, 30','Скамья у газона'),
    ('seat-end','Ильинская, 30','Планки, крепления и урна'),
    ('footpath','Ильинская, 30','Подход со стороны проезда'),
    ('greenhouse','Ильинская, 30','Низкая ограда вдоль газона'),
    ('south-edge','Ильинская, 30','Взгляд на северную сторону двора'),
    ('aerial','Ильинская, 30','Вид с высоты 19 м над уровнем глаз'),
    ('tree','Ильинская, 30','Опушка за площадкой'),
    ('steps','Ильинская, 30','Первый подъезд'),
    ('canopy','Ильинская, 30','Крыльцо под козырьком'),
    ('frunze53','Фрунзе, 53','Вход со стороны проезда'),
    ('seat53','Фрунзе, 53','Опоры на разных уровнях бордюра'),
    ('verge','Фрунзе, 53','Первый подъезд и палисадники'),
    ('lane','Фрунзе, 53','Свободный проезд · контрольный вид'),
    ('pole','Фрунзе, 53','Основание существующей опоры'),
    ('container','Служебный проезд','Контейнер на стыке газона и асфальта'),
    ('frunze51','Фрунзе, 51','Общий вид детской площадки'),
    ('green','Фрунзе, 51','Проходы между секциями ограды'),
    ('stairs51','Фрунзе, 51','Плитка перед третьим подъездом'),
    ('entry51','Фрунзе, 51','Цветник и отмостка'),
    ('meadow','Фрунзе, 51','Тропа от лужайки к площадке'),
    ('path','Между домами','Кромка грунтовой дорожки'),
    ('east','Восточный двор','Горка с двускатной крышей'),
    ('lawn','Восточный двор','Тропа к горке'),
    ('doors','Фрунзе, 49 к2','Озеленение внутреннего угла'),
    ('garden','Фрунзе, 49 к2','Цветник у четвёртого подъезда'),
    ('north','Северный двор','Площадка у детского сада'),
    ('mobile','Ильинская, 30','Быстрый режим графики'),
]
PAGE="""<!doctype html>
<html lang="ru">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Дворы · Фрунзе</title>
<style>
* {box-sizing:border-box}
html {font:16px/1.4 system-ui,-apple-system,sans-serif;background:#eff0e9;color:#233633}
body {margin:0 auto;padding:clamp(12px,2vw,24px);max-width:1380px}
header,nav,footer,.legend {display:flex;align-items:center;justify-content:space-between;gap:.8rem;flex-wrap:wrap}
header {margin-bottom:1rem} h1,p {margin:0} h1 {font-size:clamp(1.35rem,3vw,2rem);font-weight:650;letter-spacing:-.035em}
header span,.tag {font-size:.75rem;text-transform:uppercase;letter-spacing:.13em;color:#4d6156;font-weight:650}
button,select,a {font:inherit;color:inherit;font-weight:540;cursor:pointer}
button,select {background:#fff;border:1px solid #bfc8bb;border-radius:.5rem;padding:.62rem .8rem;min-height:43px}
button:hover,select:hover {border-color:#32705a}
:focus-visible {outline:3px solid #c58d22;outline-offset:3px}
select {width:min(50vw,35rem);text-overflow:ellipsis}
nav {gap:.35rem}
figure {position:relative;overflow:hidden;isolation:isolate;aspect-ratio:8 / 5;margin:0 auto;background:#d2d9d1;width:min(100%,113.6vh);border-radius:.715rem;max-width:100%}
figure img {position:absolute;inset:0;display:block;width:100%;height:100%;pointer-events:none}
#old {clip-path:inset(0 calc(100% - var(--line)) 0 0)}
#cut {position:absolute;left:var(--line);height:100%;border-left:2px solid white;transform:translateX(-1px);box-shadow:0 0 8px #0016}
#cut::after {position:absolute;content:"↔";color:#233633;background:white;display:grid;place-items:center;top:50%;width:2.5rem;height:2.5rem;border-radius:50%;font-size:1.28rem;transform:translate(-51%,-50%);box-shadow:0 1px 10px #102a2055}
input[type=range] {position:absolute;inset:0;display:block;width:100%;height:100%;margin:0;opacity:0;cursor:ew-resize;touch-action:pan-y}
figure:focus-within {outline:3px solid #bf852c;outline-offset:3px}
.legend {margin:.72rem 0}.legend div {display:flex;gap:.3rem}
.legend button {background:transparent;padding:.4rem .75rem;border-color:transparent}
.legend [aria-pressed=true] {background:#224f44;color:white}
figcaption {position:absolute;top:.75rem;left:.75rem;right:.75rem;display:flex;justify-content:space-between;pointer-events:none}
figcaption b {border-radius:.4rem;background:#102d28dd;color:white;padding:.27rem .62rem;font-size:.84rem}
footer {padding-top:.78rem;border-top:1px solid #c9d0c6;font-size:.84rem;color:#485f55}
a {text-underline-offset:.2rem} a+a {margin-left:.7rem}
@media (max-width:820px){nav{width:100%}select{flex:1;min-width:0}.legend{gap:.38rem}.legend div{width:100%}.legend button{flex:1}.legend strong{font-size:.96rem}figure{width:100%}}
</style>
<header><div><span>Ярославль · Фрунзе</span><h1 id="place">Дворы</h1></div>
<nav aria-label="Снимки">
<button id="prev" aria-label="Предыдущий вид">←</button>
<select id="gallery" aria-label="Выберите вид"></select>
<button id="next" aria-label="Следующий вид">→</button>
</nav></header>
<figure style="--line:50%">
<img id="new" alt="После обновления"><img id="old" alt="До обновления">
<div id="cut"></div>
<figcaption><b id="before">До</b><b id="after">После</b></figcaption>
<input id="split" aria-label="Доля исходного вида слева" type="range" min="0" max="100" value="50">
</figure>
<div class="legend"><strong id="view" aria-live="polite"></strong><div>
<button data-set="100">До</button><button data-set="50">Сравнить</button><button data-set="0">После</button></div></div>
<footer><p>Игровые виды с одной точки · Unity · 1344 × 840<br>Передвиньте разделитель, чтобы сравнить детали. Люди и транспорт могут смещаться.</p>
<p><a id="a" href="#">До · PNG</a><a id="b" href="#">После · PNG</a></p></footer>
<script>
const views=__VIEWS__;
const el=id=>document.getElementById(id), gallery=el('gallery'), split=el('split');
let index=0;
for (const [id,place,title] of views) gallery.add(new Option(place+' · '+title,id));
function show(i) {
    index=(i+views.length)%views.length;
    const [id,place,title]=views[index];
    gallery.value=id;
    el('place').textContent=place;
    el('view').textContent=String(index+1).padStart(2,'0')+' / '+views.length+'   ·   '+title;
    el('old').src=el('a').href='before/'+id+'.png';
    el('new').src=el('b').href='after/'+id+'.png';
    el('old').alt=title+' до обновления';
    el('new').alt=title+' после обновления';
    if (location.hash.slice(1)!==id) location.hash=id;
}
function readHash() {show(Math.max(0,views.findIndex(v=>v[0]===location.hash.slice(1))))}
function compare(value) {
    split.value=value;
    document.querySelector('figure').style.setProperty('--line',value+'%');
    el('before').hidden=value<13;
    el('after').hidden=value>87;
    el('after').style.marginLeft='auto';
    el('cut').hidden=value==0 || value==100;
    for (let b of document.querySelectorAll('[data-set]')) b.setAttribute('aria-pressed',String(value==b.dataset.set));
}
el('prev').onclick=()=>show(index-1);
el('next').onclick=()=>show(index+1);
gallery.onchange=()=>show(gallery.selectedIndex);
split.oninput=()=>compare(split.valueAsNumber);
for (let b of document.querySelectorAll('[data-set]')) b.onclick=()=>compare(Number(b.dataset.set));
window.onhashchange=readHash;
readHash();
compare(50);
</script></html>"""

def write(folder):
    poses=(UNITY/'AgentScripts/CourtyardProof.cs').read_text()
    names=re.findall(r'await View\("([^"]+)"',poses)
    assert len(VIEWS)==len(names)==len(set(names))
    assert {v[0] for v in VIEWS}==set(names)
    for name in names:
        for group in ('before','after'):
            path=folder/group/(name+'.png')
            with path.open('rb') as f: header=f.read(24)
            assert header[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',header[16:])==(1344,840),path
    html=PAGE.replace('__VIEWS__',json.dumps(VIEWS,ensure_ascii=False))
    (folder/'index.html').write_text(html,encoding='utf-8')
    print('Checked',len(VIEWS),'pairs. Open',folder.name+'/index.html')

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--folder',type=Path,default=UNITY/'CourtyardProof')
    write(cli.parse_args().folder)
