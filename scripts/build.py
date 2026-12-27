from pathlib import Path
import sys, shutil, json, html

src, dst = map(Path, sys.argv[1:3])
dst.mkdir(parents=True, exist_ok=True)
files = [p for p in src.rglob('*') if p.is_file() and '__MACOSX' not in p.parts and not p.name.startswith('._')]
existing = next((p for p in files if p.name.lower() == 'index.html'), None)
if existing:
    root = existing.parent
    for p in files:
        if p.is_relative_to(root):
            out = dst / p.relative_to(root)
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, out)
    print('Preserved existing site', len(list(dst.rglob('*'))))
    sys.exit(0)

imgs = [p for p in files if p.suffix.lower() in ('.jpg','.jpeg','.png','.webp')]
large = [p for p in imgs if any(x.lower() in ('large','full','originals') for x in p.parts)]
thumbs = [p for p in imgs if any(x.lower() in ('thumbnails','thumbs','small') for x in p.parts)]
if not large: large = imgs
if not large: raise SystemExit('No images found in archive')
def key(p):
    return p.stem.lower()
thumbmap = {key(p):p for p in thumbs}
items = []
for i, p in enumerate(sorted(large, key=lambda p:p.name.lower())):
    ext = p.suffix.lower()
    dest = f'images/{i:03d}{ext}'
    (dst/'images').mkdir(exist_ok=True)
    shutil.copy2(p, dst/dest)
    t = thumbmap.get(key(p))
    if t:
        tdest = f'thumbs/{i:03d}{t.suffix.lower()}'
        (dst/'thumbs').mkdir(exist_ok=True)
        shutil.copy2(t, dst/tdest)
    else:
        tdest = dest
    items.append({'src':dest,'thumb':tdest})
print('Posters:',len(items))
if len(items) < 80: raise SystemExit('Unexpectedly few posters; refusing incomplete publication')
page = r'''<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Poster Wall</title><style>
*{box-sizing:border-box}html,body{margin:0;background:#111}body{overflow-x:hidden}
.wall{columns:5;column-gap:0}.tile{display:block;width:100%;margin:0;break-inside:avoid;cursor:zoom-in}
.tile img{display:block;width:100%;height:auto}
@media(max-width:1000px){.wall{columns:3}}@media(max-width:560px){.wall{columns:2}}
.viewer{position:fixed;inset:0;background:rgba(0,0,0,.96);display:none;align-items:center;justify-content:center;z-index:5}
.viewer.open{display:flex}.viewer img{max-width:96vw;max-height:94vh;object-fit:contain;cursor:zoom-in;transition:transform .15s}
.viewer.zoom img{max-width:none;max-height:none;transform:scale(1.7);cursor:zoom-out}
.close,.prev,.next{position:absolute;background:transparent;color:#fff;border:0;cursor:pointer;font:32px Arial;padding:12px;opacity:.8}
.close{right:12px;top:6px}.prev{left:10px;top:50%}.next{right:10px;top:50%}
</style></head><body><main class="wall" id="wall"></main>
<div class="viewer" id="viewer" role="dialog" aria-modal="true"><img id="full" alt=""><button class="close" id="close" aria-label="Закрыть">×</button><button class="prev" id="prev" aria-label="Предыдущий">‹</button><button class="next" id="next" aria-label="Следующий">›</button></div>
<script>
const items=__ITEMS__;
const wall=document.getElementById('wall'),viewer=document.getElementById('viewer'),full=document.getElementById('full');
let selected=0;
items.forEach((item,i)=>{const a=document.createElement('a');a.className='tile';a.href=item.src;const img=document.createElement('img');img.src=item.thumb;img.alt='Постер '+(i+1);img.loading=i<12?'eager':'lazy';a.appendChild(img);a.addEventListener('click',e=>{e.preventDefault();show(i)});wall.appendChild(a)});
function show(i){selected=(i+items.length)%items.length;full.src=items[selected].src;viewer.classList.add('open');viewer.classList.remove('zoom');document.body.style.overflow='hidden'}
function close(){viewer.classList.remove('open','zoom');document.body.style.overflow=''}
document.getElementById('close').onclick=close;document.getElementById('prev').onclick=()=>show(selected-1);document.getElementById('next').onclick=()=>show(selected+1);
full.onclick=()=>viewer.classList.toggle('zoom');
viewer.addEventListener('click',e=>{if(e.target===viewer)close()});
document.addEventListener('keydown',e=>{if(!viewer.classList.contains('open'))return;if(e.key==='Escape')close();if(e.key==='ArrowLeft')show(selected-1);if(e.key==='ArrowRight')show(selected+1)});
</script></body></html>'''
(dst/'index.html').write_text(page.replace('__ITEMS__',json.dumps(items,ensure_ascii=False)),encoding='utf-8')
