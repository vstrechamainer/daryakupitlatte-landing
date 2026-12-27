"""Предметы и куски для блоков страницы: фабрика, телефон, лупа, договор, кабина"""
from scene import *
def rr(x,y,w,h,r): return box(x+r,y+r,x+w-r,y+h-r).buffer(r)
def ask(x,y,s,col=INK):
    a=[(-26,-26),(-20,-46),(2,-54),(24,-42),(24,-20),(6,-4),(0,18)]
    g=unary_union([stroke(a,17,15).buffer(1.5),blob(0,42,11,j=.05)]);return path(A.translate(A.scale(g,s,s,origin=(0,0)),x,y),col)
def factory():
    o=path(blob(300,-318,34,26),C['pink'][0])+path(blob(352,-352,44,32),C['pink'][0])
    o+=fig(cut([(272,-290),(322,-292),(330,-120),(264,-120)],2),'red',rays,0,17,7)
    roof=cut([(0,-150),(0,-218),(84,-168),(84,-224),(168,-168),(168,-224),(252,-166),(252,-140)],2)
    b=cut([(0,-160),(400,-158),(402,0),(-2,0)],3)
    o+=fig(roof,'navy',speck,1,.8)+fig(b,'blue',grain,.8,1)
    o+=''.join(path(cut([(x,-122),(x+52,-124),(x+51,-82),(x+1,-81)],1),C['yellow'][0]) for x in(28,104,180,322))
    return o+fig(cut([(262,-92),(306,-93),(307,0),(261,0)],1),'orange',grain,1,.7)+path(cut([(28,-52),(232,-54),(231,-38),(29,-37)],1),BG)
def sheet(w=210,h=280,ink='blue'):
    o=path(cut([(0,0),(w-46,-3),(w,42),(w+3,h),(-3,h-3)],2),'#fffdf4')+path(cut([(w-46,-3),(w,42),(w-44,44)]),C[ink][0])
    for i,l in enumerate((.42,.76,.7,.78,.5)): o+=path(cut([(24,46+i*31),(24+w*l,45+i*31),(24+w*l,57+i*31),(24,58+i*31)],1.2),C[ink][0] if i else INK)
    return o
def contract():
    r=blob(150,232,44,j=.04);y=yuan(150,232,48,-12)
    pen=A.rotate(cut([(0,0),(22,0),(22,128),(11,156),(0,128)]),32,origin=(0,0))
    return sheet()+path(r.difference(r.buffer(-7)),C['red'][0])+path(y,C['red'][0])+f'<g transform="translate(246 86)">{fig(pen,"red",rays,120,13,3)}</g>'
def phone():
    o=path(rr(0,0,170,300,24),INK)+fig(rr(12,16,146,264,14),'blue',speck,.5,.8)
    o+=path(unary_union([rr(28,40,108,74,14),cut([(40,104),(66,106),(38,132)])]),BG)+f'<g transform="translate(52 66) scale(.42)">{parcel(110,80,34,"red","pink","pink",BG,False)}</g>'
    return o+path(unary_union([rr(52,150,94,50,14),cut([(110,190),(136,190),(140,216)])]),C['yellow'][0])+path(cut([(68,166),(130,165),(130,172),(68,173)]),INK)+path(cut([(68,180),(108,179),(108,186),(68,187)]),INK)
def lens():
    r=blob(120,120,112,k=11,j=.02);h=A.rotate(rr(106,226,30,140,10),-42,origin=(120,120))
    return f'<g transform="translate(30 60)">{parcel(200,150,60,"blue","navy","blue",BG,False)}</g>'.replace('translate(30 60)','translate(10 150)')+fig(h,'red',rays,45,13,3)+path(r,INK)+fig(r.buffer(-15),'pink',speck,.5,.9)+ask(120,122,1.15)
def nodoc():
    return S['boxRed']+f'<g transform="translate(300 -10) rotate(7)"><path d="M0 0H118L156 38V226H0Z" fill="none" stroke="{INK}" stroke-width="7" stroke-dasharray="19 14"/></g>'
def cost():
    def c(x,y,col): 
        g=blob(x,y,104,30,j=.02);e=unary_union([g,A.translate(g,0,24),box(x-103,y,x+103,y+24)]);return path(e,C[col][1])+path(g,C[col][0])
    a=''.join(c(110+dx,250-i*27,k) for i,(dx,k) in enumerate(((0,'yellow'),(6,'blue'),(-5,'yellow'),(4,'pink'))))
    g=blob(300,120,112,k=11,j=.03);return a+path(g,C['blue'][0])+path(speck(g,1,1).difference(blob(300,120,64)),C['blue'][1])+ask(300,122,1.25,BG)
def cab():
    c=cut([(0,-262),(104,-268),(168,-150),(212,-134),(214,-30),(0,-28)],2);w=cut([(40,-238),(94,-241),(140,-149),(41,-146)],1)
    return fig(c,'blue',speck,1.4,1)+path(w,BG)+path(cut([(84,-240),(97,-240),(144,-149),(130,-149)]),C['yellow'][0])+path(cut([(184,-116),(214,-114),(214,-90),(186,-92)]),C['yellow'][0])+path(cut([(56,-122),(88,-123),(88,-113),(56,-112)]),INK)
P={'factory':factory(),'phone':phone(),'lens':lens(),'contract':contract(),'cost':cost(),'nodoc':nodoc(),'lorry':truck('blue','red',gr,470),
 'pay':f'<g transform="translate(0 150) rotate(-10)">{S["noteBlue"]}</g><g transform="translate(236 118) scale(.72)">{S["coinPink"]}</g>',
 **{k:S[k] for k in('coinBlue','coinPink','yuanRed','boxBlue','notePink','noteBlue')},'tt':T['tail'],'tf':T['far'],'tb':T['body'],'th':T['head'],'tl':T['load'],'wheel':wheel(0,0,41)}
VB={'nodoc':'-10 -66 490 292','factory':'-8 -388 420 392','cost':'-4 0 424 310','phone':'-4 -4 178 308','lens':'-2 0 290 310','contract':'-8 -8 270 296','pay':'-8 -14 372 290'}
u=lambda k:f'<use href="#{k}"/>'
def art(k,cls='bob'): return f'<svg class="a-{k}" viewBox="{VB[k]}" preserveAspectRatio="xMinYMax meet" aria-hidden="true"><g class="{cls}">{u(k)}</g></svg>'
catu=lambda: f'<g class="tail">{u("tt")}</g>{u("tf")}<g class="load">{u("tl")}</g>{u("tb")}<g class="head">{u("th")}</g>'
rigu=f'<svg class="rig" viewBox="-8 -8 740 742" role="img" aria-label="Тигр-курьер едет на крыше фуры"><g class="drive"><g transform="translate(0 730)">{rig_truck}</g><g transform="translate(4 12) scale(.72)">{catu()}</g></g></svg>'
faceu=f'<svg class="face" viewBox="362 66 360 350" aria-hidden="true">{u("th")}</svg>'
tick=f'<svg class="tick" viewBox="0 0 40 36" aria-hidden="true">{path(cut([(2,18),(9,11),(16,20),(33,2),(39,8),(17,33)]),INK)}</svg>'
end=f'<svg class="poster" viewBox="0 0 760 600" preserveAspectRatio="xMidYMax slice" aria-hidden="true">'+U('yuanRed',150,120,0,.72,'bob')+U('coinBlue',420,130,0,.8,'spin')+U('coinPink',690,60,0,.8,'bob')+U('noteBlue',560,268,14,.86,'bob')+U('boxBlue',80,300,-8,.8,'bob')+U('lorry',110,604,-2,.98,'drive')+'</svg>'
PARTS={**{f'A_{k.upper()}':art(k) for k in VB},'TIGERU':f'<svg class="stand" viewBox="0 20 740 574" role="img" aria-label="Тигр-курьер">{catu()}</svg>','CAB':f'<svg class="cab" viewBox="-3 -272 222 246" aria-hidden="true">{cab()}</svg>',
 'WHEEL':'<svg class="wheel" viewBox="-43 -43 86 86" aria-hidden="true"><use href="#wheel"/></svg>','LORRY':f'<svg class="lorry" viewBox="-10 -310 695 315" aria-hidden="true"><g class="drive">{u("lorry")}</g></svg>','TICK':tick,'HEAD':f'<svg class="hi" viewBox="356 62 372 362" role="img" aria-label="Тигр-курьер"><g class="head">{u("th")}</g></svg>','POSTER':end,
 'NOTES':'<svg class="notes" viewBox="-10 -40 420 280" aria-hidden="true">'+U('notePink',90,60,12,1,'bob')+U('noteBlue',10,60,-12,1,'bob')+'</svg>'}
bankd='<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>'+''.join(f'<g id="{k}">{v}</g>' for k,v in P.items())+'</defs></svg>'
