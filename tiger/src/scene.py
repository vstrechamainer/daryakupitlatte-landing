"""Общие элементы айдентики: предметы, маскот, композиции постера"""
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

# --- хедер: встречные дуги, крап густеет к краю
def fan(r):
    o=[];n=int(r*r/270)
    for _ in range(n):
        x=r*R.random()**.42*.99;y=R.uniform(-1,1)*math.sqrt(r*r-x*x)*.99;a=R.choice((1.3,1.8,2.4,3.4))*(.6+.7*x/r)
        k=R.choice((3,4,4,5));t0=R.random()*6;q=[(x+a*R.uniform(.8,1.7)*math.cos(t0+t*6.283/k),y+a*math.sin(t0+t*6.283/k)) for t in range(k)]
        p=[(round(u*2)/2,round(v*2)/2) for u,v in q];s=f'M{p[0][0]:g} {p[0][1]:g}'
        for (u0,v0),(u,v) in zip(p,p[1:]): s+=f'l{u-u0:g} {v-v0:g}'
        o.append(s+'z')
    A1=[math.radians(-78+156*i/90) for i in range(91)]
    rim=Polygon([(r*math.cos(t),r*math.sin(t)) for t in A1]+[((r-max(0,math.cos(t))**1.5*r*.042*R.uniform(.5,1.4)-.6)*math.cos(t),(r-max(0,math.cos(t))**1.5*r*.042*R.uniform(.5,1.4)-.6)*math.sin(t)) for t in A1[::-1]]).buffer(0)
    return f'<path d="{"".join(o)}{d(rim)}"/>'
FANS={f'fan{i}':fan(r) for i,r in enumerate((176,264,352,440))}
def arcs():
    o=''
    for side in 'lr':
        o+=f'<g class="{side}">'
        for i,x in enumerate((240,328,416,504)):
            t=f'translate({x} 450)' if side=='l' else f'translate({1600-x} 450) scale(-1 1)'
            o+=f'<g transform="{t}"><g class="wave w{i}"><use href="#fan{i}"/></g></g>'
        o+='</g>'
    return o
rig_truck=truck('yellow','red',sp)
rig_load=f'<g transform="translate(196 170)">{parcel(150,104,44,"red","pink","pink",BG,False)}</g><g transform="translate(236 78) rotate(-4)">{parcel(104,78,32,"blue","navy","blue",BG,False)}</g>'
def cat(load=None): return f'<g class="tail">{T["tail"]}</g>{T["far"]}<g class="load">{load or T["load"]}</g>{T["body"]}<g class="head">{T["head"]}</g>'
rig=f'<svg class="rig" viewBox="-8 -8 740 742" role="img" aria-label="Тигр-курьер едет на крыше фуры"><g class="drive"><g transform="translate(0 730)">{rig_truck}</g><g transform="translate(4 12) scale(.72)">{cat(rig_load)}</g></g></svg>'
face=f'<svg class="face" viewBox="362 66 360 350" aria-hidden="true">{T["head"]}</svg>'
def svg(vb,body): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}">{body}</svg>'
FONTS={'@@LATIN@@':b64('dela-gothic-one-latin-400-normal.woff2'),'@@CYR@@':b64('dela-gothic-one-cyrillic-400-normal.woff2'),'@@TEXT@@':b64('manrope.woff2')}
