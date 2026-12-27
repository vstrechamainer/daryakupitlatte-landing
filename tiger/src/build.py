"""Собирает ../index.html: python3 build.py (нужен пакет shapely)"""
import base64, re
from art import *
rd=lambda p:open(p,encoding='utf-8').read(); b64=lambda p:base64.b64encode(open(p,'rb').read()).decode()
sp=lambda q:speck(q,1.1,1.3); gr=lambda q:grain(q,1,1.25)
S={
 'truckA':truck('yellow','red',sp), 'truckB':truck('blue','yellow',gr,470),
 'coinBlue':coin(190,'blue',BG,'speck'),'coinPink':coin(170,'pink',INK,'speck'),'coinYel':coin(150,'yellow',INK,'rings'),'coinNavy':coin(230,'blue',BG,'rings'),
 'boxRed':parcel(270,210,86,'red','pink','pink'),'boxBlue':parcel(230,180,72,'blue','navy','blue'),'boxYel':parcel(330,250,100,'yellow','orange','yellow'),
 'notePink':note(280,140,'pink',lambda q:rays(q,12,14,4)),'noteBlue':note(260,132,'blue',lambda q:grain(q,1,1)),
 'yuanRed':fig(yuan(0,0,230,8),'red',rays,70,12,4),'yuanBlue':fig(yuan(0,0,200,-10),'blue',grain,1.2,1),
}
def U(n,x,y,r=0,s=1,m=''): return f'<g transform="translate({x} {y}) rotate({r}) scale({s})"><g class="{m}"><use href="#{n}"/></g></g>'
desk=[U('coinYel',620,0,0,1.0,'spin'),U('boxRed',-60,52,-14,1.06,'bob b2'),U('notePink',310,30,18,.8,'bob'),U('coinBlue',1040,-30,0,1.05,'spin s2'),U('noteBlue',1200,322,-20,.72,'bob b3'),U('coinPink',1530,120,0,1.0,'spin'),
 U('truckB',-262,560,-3,.86,'drive'),U('yuanRed',1490,470,0,.8,'bob b2'),U('boxYel',-70,716,8,.98,'bob b3'),U('yuanBlue',400,810,0,.68,'bob'),U('truckA',1036,872,-3,.665,'drive d2')]
mob=[U('coinYel',150,-10,0,1.0,'spin'),U('boxRed',-110,190,-14,.95,'bob b2'),U('notePink',330,62,14,.86,'bob'),U('coinBlue',790,60,0,1.0,'spin s2'),U('yuanRed',735,410,0,.72,'bob b2'),U('yuanBlue',62,1165,0,.62,'bob'),
 U('truckA',-250,1592,-4,.98,'drive d2'),U('coinPink',748,1440,0,.98,'spin'),U('boxBlue',560,1590,8,.9,'bob b3')]
sq=[U('coinYel',395,-28,0,.8,'spin'),U('boxRed',10,20,-14,.72,'bob b2'),U('coinBlue',700,-40,0,.86,'spin s2'),U('coinPink',935,150,0,.8,'spin'),U('notePink',85,262,14,.5,'bob'),U('yuanRed',905,440,0,.6,'bob b2'),
 U('yuanBlue',95,730,0,.55,'bob'),U('truckB',130,994,-3,.56,'drive'),U('boxBlue',690,850,8,.74,'bob b3')]
T=tiger()
defs='<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>'+''.join(f'<g id="{k}">{v}</g>' for k,v in S.items())+'</defs></svg>'
tg='<svg class="tiger" viewBox="0 0 740 596" role="img" aria-label="Тигр-курьер с посылками на спине">'+f'<g class="tail">{T["tail"]}</g>{T["far"]}<g class="load">{T["load"]}</g>{T["body"]}<g class="head">{T["head"]}</g></svg>'
h=rd('page.html')
for a,b in {'@@LATIN@@':b64('dela-gothic-one-latin-400-normal.woff2'),'@@CYR@@':b64('dela-gothic-one-cyrillic-400-normal.woff2'),'@@TEXT@@':b64('manrope.woff2'),'@@DEFS@@':defs,'@@DESK@@':''.join(desk),'@@SQ@@':''.join(sq),'@@MOB@@':''.join(mob),'@@TIGER@@':tg}.items():h=h.replace(a,b)
open('../index.html','w',encoding='utf-8').write(h);print(len(h)//1024,'KB')
