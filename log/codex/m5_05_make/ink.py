import os,math,sys,random,re,contextlib,cairo,io
from math import sin,cos,pi,hypot,atan2,radians,sqrt
from PIL import Image,ImageDraw,ImageFont
base=os.path.dirname(os.path.abspath(__file__))+'/../../'
given=base+'given/'
out=base+'out/'
W,H=1920,1080
ink='130e1a'
night='100d16'
cream='fbeacb'
gold='eca858'
fire='ffce88'
skin='d98260'
flesh='f1ac7e'
rose='ba574a'
shadow='813744'
wine='4e2335'
red='d73939'
rhigh='ff704a'
rdark='771c31'
pant='302639'
pale='554059'
mint='8af3e1'
white='f2fffc'
def rgb(cl):
    return tuple(int(cl[i:i+2],16)/255 for i in range(0,len(cl),2))
def init():
    global c,surf
    surf=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H)
    c=cairo.Context(surf)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    box(0,0,W,H,'1d1922')
def result():
    surf.flush()
    return Image.frombuffer('RGB',(W,H),surf.get_data(),'raw','BGRX',0,1)
def paint(col):
    if type(col)==str:c.set_source_rgba(*rgb(col))
    else:c.set_source(col)
def stops(g,cs):
    for i,k in enumerate(cs):
        p,col=k if type(k)==tuple else (i/(len(cs)-1),k)
        g.add_color_stop_rgba(p,*rgb(col+"ff" if len(col)==6 else col))
    return g
def grad(x,y,X,Y,*cs):
    return stops(cairo.LinearGradient(x,y,X,Y),cs)
def sun(x,y,r,*cs):
    return stops(cairo.RadialGradient(x,y,0,x,y,r),cs)
def end(f,l=None,w=1):
    if f:
        paint(f)
        c.fill_preserve()
    if l:
        paint(l)
        c.set_line_width(w)
        c.stroke()
    else:c.new_path()
def box(x,y,w,h,f,r=0,l=None,d=1):
    if not r:c.rectangle(x,y,w,h)
    else:
        for i,(X,Y) in enumerate([(x+w-r,y+r),(x+w-r,y+h-r),(x+r,y+h-r),(x+r,y+r)]):
            c.arc(X,Y,r,(i-1)*pi/2,i*pi/2)
        c.close_path()
    end(f,l,d)
def oval(x,y,a,b,f,l=None,w=1,t=0):
    c.save()
    c.translate(x,y)
    c.rotate(radians(t))
    c.scale(a,b)
    c.arc(0,0,1,0,2*pi)
    c.restore()
    end(f,l,w)
@contextlib.contextmanager
def at(x=0,y=0,t=0,s=1,sy=None):
    c.save()
    c.translate(x,y)
    c.rotate(radians(t))
    c.scale(s,sy if sy is not None else s)
    yield
    c.restore()
@contextlib.contextmanager
def faded(a):
    c.push_group()
    yield
    c.pop_group_to_source()
    c.paint_with_alpha(max(0,min(1,a)))
def path(st):
    if type(st)!=str:
        c.move_to(*st[0])
        for pt in st[1:]:
            if len(pt)==2:c.line_to(*pt)
            elif len(pt)==4:quad(*pt)
            else:c.curve_to(*pt)
        return
    parts=iter(re.findall(r'[a-zA-Z]|-?(?:\d+\.?\d*|\.\d+)(?:e[-+]\d+)?',st))
    for ch in parts:
        if ch.isalpha():
            op=ch.upper()
            if op=='Z':
                c.close_path()
                continue
            x=float(next(parts))
        else:x=float(ch)
        y=float(next(parts))
        if op=='M':
            c.move_to(x,y)
            op='L'
        elif op=='C':c.curve_to(x,y,*[float(next(parts)) for i in range(4)])
        elif op=='Q':quad(x,y,float(next(parts)),float(next(parts)))
        else:c.line_to(x,y)
def quad(x,y,u,v):
    a,b=c.get_current_point()
    c.curve_to((a+2*x)/3,(b+2*y)/3,(u+2*x)/3,(v+2*y)/3,u,v)
def p(f,st,l=None,w=1):
    path(st)
    end(f,l,w)
def line(l,w,st):p(None,st,l,w)
@contextlib.contextmanager
def clip(st):
    c.save()
    path(st)
    c.clip()
    yield
    c.restore()
def jost(size,weight):
    font=ImageFont.truetype(given+'fonts/Jost-VF.ttf',size)
    font.set_variation_by_axes([weight])
    return font
def caption(im):
    d=ImageDraw.Draw(im)
    f,b=jost(53,410),jost(53,600)
    x,y=130,168
    d.text((x,y),'Sitting out:',font=b,fill='#fdf4e3',anchor='ls')
    d.text((x+d.textlength('Sitting out:',font=b),y)," France's civil service,",font=f,fill='#fdf4e3',anchor='ls')
    d.text((x,y+67),'off US meeting apps by 2027',font=f,fill='#fdf4e3',anchor='ls')
def room():
    box(0,0,W,H,grad(0,0,W,H,'251e2b','1d1922','171420'))
def slot(corners):
    a,b,u,v=corners
    def pair(t):return tuple(x+(y-x)*t for x,y in zip(a,b)),tuple(x+(y-x)*t for x,y in zip(u,v))
    for k,color in [(1,'488380'),(.84,mint),(.43,white)]:
        i,j=pair(.5-k/2)
        m,n=pair(.5+k/2)
        p(color,[i,m,n,j])
def sat(x):return max(0.,min(1.,x))
def lerp(a,b,t):return a+(b-a)*t
def smooth(x):
    x=sat(x)
    return (3-2*x)*x*x
def step(t,a,b):return smooth((t-a)/(b-a))
def key(t,*pairs):
    """Cubic Hermite on timed poses. Flat at extrema, monotone through inbetweens."""
    if t<=pairs[0][0]:return pairs[0][1]
    for i in range(1,len(pairs)):
        a,x=pairs[i-1]
        b,y=pairs[i]
        if t<=b:
            def slope(j):
                if j==0 or j==len(pairs)-1:return 0
                v,u=pairs[j-1]
                m,n=pairs[j]
                r,s=pairs[j+1]
                p=(n-u)/(m-v)
                q=(s-n)/(r-m)
                return 2*p*q/(p+q) if p*q>0 else 0
            d=(t-a)/(b-a)
            return lerp(x,y,smooth(d))+(b-a)*d*(1-d)*((1-d)*slope(i-1)-d*slope(i))
    return pairs[-1][1]
def blink(t,*frames):
    return min([key(t,(f-3,1),(f,0),(f+1,0),(f+5,1)) for f in frames]+[1])
def move(x,y,th,u,v):
    t=radians(th)
    return x+cos(t)*u-sin(t)*v,y+sin(t)*u+cos(t)*v
def shake(t):
    return sin(1.37*t+.52*sin(t*.6))+.41*sin(1.74*t-1)+.38*sin(t*.73)

def portion(shape,fraction):
    path(shape)
    pts=[a for op,a in c.copy_path_flat()]
    c.new_path()
    total=sum(hypot(x-u,y-v) for (x,y),(u,v) in zip(pts,pts[1:]))
    dist=total*sat(fraction)
    seq=pts[:1]
    for (x,y),(u,v) in zip(pts,pts[1:]):
        d=hypot(x-u,y-v)
        if dist<d:
            seq.append((lerp(x,u,dist/d),lerp(y,v,dist/d)))
            break
        dist-=d
        seq.append((u,v))
    return seq

@contextlib.contextmanager
def masked(pattern):
    c.push_group()
    yield
    c.pop_group_to_source()
    c.mask(pattern)

@contextlib.contextmanager
def tint(cl):
    c.push_group()
    yield
    group=c.pop_group()
    c.set_source(group)
    c.paint()
    paint(cl)
    c.mask(group)
def screen_mask(glow):
    paint(glow)
    c.identity_matrix()
    c.mask(grad(0,270,0,446,'ffffff00','ffffffff'))
