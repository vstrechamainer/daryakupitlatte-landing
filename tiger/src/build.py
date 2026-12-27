"""Собирает хедер, постер и страницу айдентики: python3 build.py (нужен пакет shapely)"""
import os
from scene import *
def page(src,out,**kw):
    h=rd(src)
    for a,b in {**FONTS,**{f'@@{k}@@':v for k,v in kw.items()}}.items(): h=h.replace(a,b)
    os.makedirs(os.path.dirname(out),exist_ok=True);open(out,'w',encoding='utf-8').write(h);print(out,len(h)//1024,'KB')
def bank(q): return '<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>'+''.join(f'<g id="{k}">{v}</g>' for k,v in q.items())+'</defs></svg>'
page('poster.html','../poster/index.html',DEFS=defs,DESK=''.join(desk),MOB=''.join(mob),SQ=''.join(sq),TIGER=tg)
page('page.html','../index.html',DEFS=bank({**FANS,**{k:S[k] for k in('coinYel','notePink','coinPink')}}),ARCS=arcs(),RIG=rig,FACE=face)
A={'tiger':svg('0 0 740 596',cat()),'tiger-face':svg('362 66 360 350',T['head']),'tiger-truck':rig.replace('<svg class="rig"','<svg xmlns="http://www.w3.org/2000/svg"'),
 'truck-yellow':svg('-10 -310 745 315',S['truckA']),'truck-blue':svg('-10 -310 695 315',S['truckB']),'box-red':svg('-8 -66 376 284',S['boxRed']),'box-blue':svg('-8 -56 322 244',S['boxBlue']),'box-yellow':svg('-8 -76 450 336',S['boxYel']),
 'coin-blue':svg('-202 -202 404 404',S['coinBlue']),'coin-pink':svg('-182 -182 364 364',S['coinPink']),'coin-yellow':svg('-162 -162 324 324',S['coinYel']),
 'note-pink':svg('-8 -12 300 160',S['notePink']),'note-blue':svg('-8 -12 280 152',S['noteBlue']),'yuan-red':svg('-130 -150 260 300',S['yuanRed']),'yuan-blue':svg('-122 -135 244 270',S['yuanBlue'])}
os.makedirs('../identity/svg',exist_ok=True)
for k,v in A.items(): open(f'../identity/svg/{k}.svg','w',encoding='utf-8').write(v)
names={'truck-yellow':'Фура жёлтая','truck-blue':'Фура синяя','box-red':'Посылка красная','box-blue':'Посылка синяя','box-yellow':'Посылка жёлтая','coin-blue':'Монета синяя','coin-pink':'Монета розовая','coin-yellow':'Монета жёлтая','note-pink':'Купюра розовая','note-blue':'Купюра синяя','yuan-red':'Юань красный','yuan-blue':'Юань синий'}
items=''.join(f'<li><a href="svg/{k}.svg" download><span>{A[k]}</span>{n}</a></li>' for k,n in names.items())
def sw(c,t,tex): g=cut([(0,0),(400,3),(397,200),(3,197)],2);return f'<svg viewBox="0 0 400 200" preserveAspectRatio="none" aria-hidden="true">{path(g,c)}{path(tex(g),t)}</svg>'
tex=''.join(f'<li>{sw(*C[c],f)}{n}</li>' for c,f,n in(('blue',lambda g:speck(g,1.2,1.2),'Крап: монеты, посылки'),('yellow',lambda g:grain(g,1,1.1),'Зерно: тигр, коробки'),('orange',lambda g:rings(g,(260,130),17,5),'Кольца: монеты'),('red',lambda g:rays(g,24,15,5),'Штрихи: купюры, боковые грани')))
page('identity.html','../identity/index.html',TIGER=cat(),FACE=face,RIG=rig,ITEMS=items,TEXTURES=tex)
