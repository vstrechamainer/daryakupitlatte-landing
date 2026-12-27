"""Рисует фигуры в технике бумажной вырезки: форма + фактура, обрезанная по форме."""
import math, random
from shapely.geometry import Polygon, Point, LineString, MultiPolygon, box
from shapely.ops import unary_union
from shapely import affinity as A
R = random.Random(8)
BG='#f3efe1'; INK='#141210'
C={'blue':('#2c84d2','#0a3fae'),'yellow':('#fcd75c','#fbae2b'),'pink':('#fb8b93','#ee4058'),'red':('#ee4058','#fb8b93'),'navy':('#0a3fae','#2c84d2'),'orange':('#fbae2b','#f58a1f')}

def polys(g):
    if g.is_empty: return []
    if g.geom_type=='Polygon': return [g]
    return [p for x in getattr(g,'geoms',[]) for p in polys(x)]
def d(g):
    o=[]
    for p in polys(g):
        for r in [p.exterior,*p.interiors]:
            c=list(r.coords)[:-1]
            o.append('M'+'L'.join(f'{x:.1f} {y:.1f}'.replace('.0','') for x,y in c)+'Z')
    return ''.join(o)
def path(g,fill): return f'<path fill="{fill}" d="{d(g)}"/>' if not g.is_empty else ''
def smooth(pts,n=8):
    o=[];k=len(pts)
    for i in range(k):
        p0,p1,p2,p3=[pts[(i+j)%k] for j in(-1,0,1,2)]
        for s in range(n):
            t=s/n
            o.append(tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-e)*t*t+(3*b-a-3*c+e)*t**3) for a,b,c,e in zip(p0,p1,p2,p3)))
    return Polygon(o).buffer(0)
def blob(cx,cy,rx,ry=None,k=9,j=.05,rot=0):
    ry=ry or rx;a0=R.random()*6
    return A.rotate(smooth([(cx+rx*math.cos(a0+i*2*math.pi/k)*R.uniform(1-j,1+j),cy+ry*math.sin(a0+i*2*math.pi/k)*R.uniform(1-j,1+j)) for i in range(k)]),rot,origin=(cx,cy))
def cut(pts,j=0): return Polygon([(x+R.uniform(-j,j),y+R.uniform(-j,j)) for x,y in pts]).buffer(0)
def stroke(pts,w0,w1=None):
    """Полоса переменной ширины"""
    w1=w0 if w1 is None else w1;L=[];Q=[];n=len(pts)
    for i,(x,y) in enumerate(pts):
        a,b=pts[max(i-1,0)],pts[min(i+1,n-1)];l=math.hypot(b[0]-a[0],b[1]-a[1]) or 1
        w=(w0+(w1-w0)*i/(n-1))/2;nx,ny=-(b[1]-a[1])/l*w,(b[0]-a[0])/l*w
        L.append((x+nx,y+ny));Q.append((x-nx,y-ny))
    return Polygon(L+Q[::-1]).buffer(0)
# --- фактуры
def inside(g):
    x0,y0,x1,y1=g.bounds
    while True:
        p=Point(R.uniform(x0,x1),R.uniform(y0,y1))
        if g.contains(p): return p.x,p.y
def bit(x,y,a,b,rot):
    k=R.choice((5,6,7));return A.rotate(Polygon([(x+a*math.cos(t*2*math.pi/k)*R.uniform(.6,1.1),y+b*math.sin(t*2*math.pi/k)*R.uniform(.6,1.1)) for t in range(k)]),rot,origin=(x,y))
def speck(g,dens=1,s=1):
    n=int(g.area/420*dens);x0,y0,x1,y1=g.bounds;cs=[(inside(g),R.uniform(.1,.22)*(x1-x0+y1-y0)) for _ in range(2)];o=[]
    for i in range(n):
        if i%3:
            (cx,cy),r=R.choice(cs);x,y=R.gauss(cx,r),R.gauss(cy,r)
        else: x,y=inside(g)
        a=R.choice((1,1,1.4,1.8,2.6,4))*s;o.append(bit(x,y,a*R.uniform(.9,1.7),a,R.uniform(0,180)))
    return unary_union(o).intersection(g)
def grain(g,dens=1,s=1,flow=None):
    o=[]
    for _ in range(int(g.area/330*dens/s/s)):
        x,y=inside(g);l=R.uniform(4,9)*s
        o.append(bit(x,y,l,R.uniform(1.4,3)*s,(R.gauss(flow,25) if flow is not None else R.uniform(0,180))))
    return unary_union(o).intersection(g)
def rings(g,c,step=15,w=4):
    x0,y0,x1,y1=g.bounds;m=max(math.hypot(x-c[0],y-c[1]) for x in(x0,x1) for y in(y0,y1));o=[];r=step*.6;ph=R.random()*6
    while r<m:
        n=max(24,int(r*.45));a=R.random()*6;end=a+2*math.pi
        while a<end:
            l=R.uniform(.5,1.9);k=max(4,int(l*n/6.3));pts=[]
            for i in range(k+1):
                t=a+l*i/k;q=r+step*.35*math.sin(3*t+ph)+R.uniform(-1,1)*step*.07;pts.append((c[0]+q*math.cos(t),c[1]+q*math.sin(t)*.94))
            o.append(stroke(pts,w*R.uniform(.45,1.3),w*R.uniform(.45,1.3)));a+=l+R.uniform(.01,.07)
        r+=step*R.uniform(.8,1.2)
    return unary_union(o).intersection(g)
def rays(g,ang,step=15,w=6):
    x0,y0,x1,y1=g.bounds;cx,cy=(x0+x1)/2,(y0+y1)/2;m=math.hypot(x1-x0,y1-y0);o=[];t=-m/2
    while t<m/2:
        a=math.radians(ang+R.uniform(-2.5,2.5));ux,uy=math.cos(a),math.sin(a);s=-m/2+R.uniform(0,40)
        while s<m/2:
            l=R.uniform(90,330);k=8;o.append(stroke([(cx+ux*(s+l*i/k)-uy*(t+R.uniform(-.8,.8)),cy+uy*(s+l*i/k)+ux*(t+R.uniform(-.8,.8))) for i in range(k+1)],w*R.uniform(.7,1.2),w*R.uniform(.1,.6)));s+=l+R.uniform(4,18)
        t+=step*R.uniform(.75,1.25)
    return unary_union(o).intersection(g)
def fig(g,col,tex=None,*a,**k):
    f,t=C[col];return path(g,f)+(path(tex(g,*a,**k),t) if tex else '')
def yuan(x,y,s,rot=0):
    P=[cut([(-46,-60),(-20,-62),(3,-20),(24,-61),(49,-58),(14,-2),(13,60),(-14,61),(-13,-2)]),cut([(-36,2),(37,-1),(36,15),(-37,17)]),cut([(-36,26),(38,24),(37,39),(-35,41)])]
    return A.translate(A.rotate(A.scale(unary_union(P),s/100,s/100,origin=(0,0)),rot,origin=(0,0)),x,y)
# --- предметы (локальные координаты)
def coin(r,col,ink,tex='rings'):
    g=blob(0,0,r,k=11,j=.035);rim=g.buffer(-r*.13);y=yuan(0,0,r*1.0,R.uniform(-9,9))
    T={'rings':lambda q:rings(q,(r*.2,r*.15),r*.085,r*.026),'speck':lambda q:speck(q,1.1,r/130),'grain':lambda q:grain(q,1,r/130)}[tex]
    f,t=C[col];hole=y.buffer(r*.035)
    return path(g,f)+path(T(g).difference(hole),t)+path(rim.difference(g.buffer(-r*.17)),t)+path(y,ink)
def parcel(w,h,q,front,side,top,ink=BG,mark=True):
    """Коробка с тремя гранями"""
    F=cut([(0,0),(w,0),(w-3,h),(4,h-2)],3);S=cut([(w,0),(w+q,-q*.62),(w+q-2,h-q*.7),(w-3,h)],2);T=cut([(0,0),(q*.95,-q*.66),(w+q,-q*.62),(w,0)],2)
    o=fig(F,front,R.choice((speck,grain)),1.0,.9)+fig(S,side,rays,90,13,4)+fig(T,top,speck,1)
    a,b=w*.4,w*.58;s=q*.95
    o+=path(unary_union([cut([(a,-1),(b,-1),(b-2,h*.42),(b-8,h*.36),(b-14,h*.43),(a+8,h*.37),(a+2,h*.42)]),cut([(a,0),(a+s,-q*.65),(b+s,-q*.64),(b,0)])]),ink)
    if mark:o+=path(yuan(w*.79,h*.75,h*.24,4),INK)
    return o
def wheel(x,y,r):
    g=blob(x,y,r,j=.03);return path(g,INK)+fig(blob(x,y,r*.6,j=.05),'yellow',grain,1.4,.55)+path(blob(x,y,r*.18),INK)
def truck(tr,cab,tex,L=520):
    """Фура: едет вправо, низ колёс на y=0"""
    b=cut([(0,-292),(L,-300),(L+4,-62),(3,-58)],3);y=yuan(L*.5,-180,150,-4)
    o=path(cut([(-6,-66),(L+190,-64),(L+188,-40),(-4,-42)]),INK)
    f,t=C[tr];o+=path(b,f)+path(tex(b).difference(y.buffer(5)),t)+path(y,BG)
    c=cut([(L+22,-232),(L+112,-238),(L+168,-140),(L+204,-128),(L+206,-52),(L+22,-50)],2);w=cut([(L+58,-212),(L+103,-215),(L+143,-139),(L+59,-136)],1)
    o+=fig(c,cab,speck,1.6,.9)+path(w,BG)+path(cut([(L+96,-214),(L+106,-214),(L+146,-139),(L+134,-139)]),C['blue'][0] if cab!='blue' else C['yellow'][0])
    o+=path(cut([(L+178,-112),(L+206,-110),(L+206,-90),(L+180,-92)]),C['yellow'][0] if cab!='yellow' else C['red'][0])+path(cut([(L+72,-118),(L+98,-119),(L+98,-111),(L+72,-110)]),INK)
    return o+''.join(wheel(x,-40,41) for x in(82,178,L+118))
def note(w,h,col,tex):
    g=cut([(0,0),(w,-6),(w+4,h-4),(3,h)],4);f,t=C[col];r=blob(w/2,h/2,h*.31,j=.04)
    return path(g,f)+path(tex(g).difference(r.buffer(4)),t)+path(g.buffer(-9).difference(g.buffer(-13)),t)+path(r,BG)+path(yuan(w/2,h/2,h*.4),INK)

def tiger():
    """Маскот: тигр-курьер. Возвращает слои для анимации. Поле 720×600, лапы на y=590"""
    S=lambda pts,j=0:path(cut(pts,j),C['navy'][0]); Y='yellow'
    # хвост
    ax=[(150,360),(98,352),(60,312),(56,254),(84,206),(74,158),(38,140)]
    from shapely.geometry import LineString as LS
    cur=smooth(ax+ax[-2:0:-1],10);import itertools
    pts=[];n=10
    for i in range(len(ax)-1):
        p0,p1,p2,p3=ax[max(i-1,0)],ax[i],ax[i+1],ax[min(i+2,len(ax)-1)]
        for s in range(n):
            t=s/n;pts.append(tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-e)*t*t+(3*b-a-3*c+e)*t**3) for a,b,c,e in zip(p0,p1,p2,p3)))
    pts.append(ax[-1]);tail=stroke(pts,50,44).union(Point(ax[-1]).buffer(22))
    t=fig(tail,Y,grain,1.3,.8);nav=[]
    for i in(14,26,38):nav.append(stroke(pts[i:i+7],70,70))
    nav.append(stroke(pts[52:],70,70).union(Point(ax[-1]).buffer(40)))
    band=unary_union(nav).intersection(tail);tail_s=t+fig(band,'navy',speck,1.5,.7)
    # дальние лапы
    far=''.join(fig(cut([(x,430),(x+74,430),(x+80,572),(x+92,590),(x+2,590)],3),'orange',grain,1,.8) for x in(222,398))
    body=smooth([(128,392),(150,296),(250,262),(380,270),(500,276),(560,350),(548,452),(440,486),(300,480),(170,480)])
    near=[cut([(142,410),(238,430),(234,566),(250,590),(142,590)],3),cut([(452,420),(546,410),(544,566),(562,590),(452,590)],3)]
    g=unary_union([body,*near]);b=fig(g,Y,grain,1.05,.95)
    st=[[(222,255),(262,252),(250,372)],[(300,255),(344,255),(318,392)],[(384,258),(424,262),(402,370)],[(262,490),(300,490),(284,412)],[(352,492),(388,490),(366,420)],[(120,378),(120,410),(196,402)],
        [(136,498),(136,522),(204,514)],[(136,544),(136,562),(196,556)],[(566,486),(566,510),(498,502)],[(566,532),(566,550),(506,544)]]
    q=unary_union([cut(s,3) for s in st]).intersection(g);b+=fig(q,'navy',speck,1.2,.7)
    toes=''.join(path(cut([(x,570),(x+5,569),(x+6,591),(x+1,591)]),INK) for x in(168,196,224,480,508,536))
    # голова
    H=smooth([(396,300),(384,214),(420,130),(500,96),(590,98),(664,136),(696,216),(682,306),(620,366),(536,382),(452,362)])
    ear=lambda x,y:fig(blob(x,y,50,j=.03),Y,grain,1.2,.8)+fig(blob(x,y+4,27,j=.05),'pink',speck,1.5,.6)
    h=ear(420,122)+ear(664,126)+fig(H,Y,grain,1.0,.95)
    m=[[(494,112),(590,110),(586,126),(500,129)],[(506,142),(580,140),(576,155),(510,158)],[(498,172),(588,169),(582,185),(502,187)],[(533,104),(551,104),(549,186),(536,186)]]
    ck=[[(376,226),(376,252),(440,248)],[(380,276),(388,302),(446,280)],[(404,326),(420,346),(462,308)],[(706,226),(706,252),(642,248)],[(702,276),(692,304),(636,280)],[(676,328),(660,348),(620,308)]]
    h+=fig(unary_union([cut(s,1) for s in m+ck]).intersection(H),'navy',speck,1,.6)
    muz=unary_union([blob(502,302,54,44,j=.03),blob(580,302,54,44,j=.03),blob(541,334,40,34,j=.03)]);h+=path(muz,BG)
    h+=path(blob(446,274,20,13,j=.06),C['pink'][0])+path(blob(638,274,20,13,j=.06),C['pink'][0])
    h+=path(smooth([(541,352),(520,340),(516,322),(541,326),(566,322),(562,340)]),C['red'][0])
    h+=path(unary_union([stroke([(541,284),(541,300),(541,318)],7),stroke([(541,318),(526,327),(508,322),(498,309)],7,4),stroke([(541,318),(556,327),(574,322),(584,309)],7,4)]),INK)
    h+=path(smooth([(516,262),(541,257),(566,262),(560,280),(541,291),(522,280)]),INK)
    h+=path(unary_union([bit(x,y,3.2,3,0) for x,y in((482,296),(494,306),(478,312),(600,296),(588,306),(604,312))]),INK)
    eye=lambda x,s:path(A.scale(smooth([(x-30,236),(x-12,214),(x+14,212),(x+30,230),(x+12,248),(x-14,249)]),s,1,origin=(x,230)),BG)+path(blob(x+4,231,15,17,j=.02),INK)+path(blob(x+9,224,5),BG)
    eyes=f'<g class="blink">{eye(490,-1)}{eye(594,1)}</g>'
    col=fig(smooth([(420,330),(470,340),(541,350),(612,340),(656,322),(668,368),(620,408),(541,424),(462,410),(416,380)]),'red',rays,8,9,3)
    med=f'<g transform="translate(541 436)">{coin(38,"blue",BG,"speck")}</g>'
    # груз
    load=f'<g transform="translate(196 170)">{parcel(150,104,44,"red","pink","pink",BG,False)}</g><g transform="translate(236 78) rotate(-4)">{parcel(104,78,32,"blue","navy","blue",BG,False)}</g>'
    return dict(tail=tail_s,far=far,body=b+toes,load=load,head=col+med+h+eyes)
