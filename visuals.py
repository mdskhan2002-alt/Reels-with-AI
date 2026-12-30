"""Procedural graphics. All coordinates use a 720 x 1280 design grid."""
import math
import os
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

@lru_cache(None)
def font(n, bold):
    name = 'arialbd.ttf' if bold else 'arial.ttf'
    path = Path(os.getenv('WINDIR','C:/Windows'))/'Fonts'/name
    return ImageFont.truetype(str(path) if path.exists() else
                              ('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf'), n)

def frame(scene, index, u, style, width):
    bg, fg, a, b, dim = (style[k] for k in ('background','ink','mint','orange','muted'))
    s = width/720
    im = Image.new('RGB',(width,width*16//9),bg)
    d = ImageDraw.Draw(im)
    def pts(values):
        return tuple(round(s*v) for v in values)
    def rect(x,y,w,h,c,r=12):
        d.rounded_rectangle(pts((x,y,x+w,y+h)),round(s*r),fill=c)
    def circle(x,y,r,c):
        d.ellipse(pts((x-r,y-r,x+r,y+r)),fill=c)
    def label(x,y,string,n,c=fg,limit=590,bold=True):
        while n>9 and font(round(n*s),bold).getlength(string)>s*limit:
            n-=1
        d.text(pts((x,y)),string,font=font(round(n*s),bold),fill=c,anchor='mm')
    def line(x,y,X,Y,c,w=3):
        d.line(pts((x,y,X,Y)),c,max(1,round(w*s)))
    def pop(t):
        return 1-(1-max(0,min(t,1)))**3
    for j in range(6):
        rect(58+j*102,108,94,6,'#343C59',3)
        if j<=index:
            rect(58+j*102,108,94*(1 if j<index else u),6,a,3)
    label(204,165,style['series'],22,a,290)
    label(595,165,f'0{index+1} / 06',22,dim)
    label(360,275+30*(1-pop(u*5)),scene['title'],76,fg,596)
    panel='#1B2242'
    rect(56,373,608,460,panel,44)
    for x in range(94,650,36):
        for y in range(410,820,36):
            circle(x,y,1.6,'#3B4565')
    art=scene.get('art','network')
    wave=math.sin(u*math.tau)
    def cup(y):
        circle(462,y,60,fg)
        circle(462,y,38,panel)
        rect(232,y-76,220,176,fg,46)
        rect(232,y-79,220,60,fg)
        rect(248,y-66,188,22,'#8C482D')
        for j in range(3):
            x=298+42*j
            for k in range(34):
                circle(x+5*math.sin(k/8+u*9+j),y-99-k*1.4,3,a)
    if art=='cup':
        cup(612+wave*9)
        circle(507,484,53,b)
        label(507,484,'?',64,bg)
        label(360,773,'A LANGUAGE MODEL',22,a)
    elif art=='fill':
        label(360,508,'I poured coffee',51)
        label(360,582,'into my',51)
        rect(223,663,274,7,a)
        if int(u*10)%2==0: rect(353,608,5,44,b)
    elif art=='tokens':
        for j,word in enumerate(['I','poured','coffee','into','my','...']):
            x=100+j%3*180
            y=489+j//3*120+56*(1-pop((u-j*.08)*5))
            rect(x,y,161,95,[a,fg,b][j%3],19)
            label(x+81,y+47,word,33,bg,144)
        label(360,757,'ILLUSTRATIVE SPLIT',20,dim)
    elif art=='scores':
        for j,(word,v) in enumerate([('cup',340),('mug',232),('shoe',52)]):
            y=484+97*j
            label(170,y,word,34)
            rect(245,y-17,350,34,'#303A5A')
            rect(245,y-17,4+v*pop((u-j*.09)*3),34,a if j==0 else b)
        label(360,767,'EXAMPLE SCORES',20,dim)
    elif art in ('spill','shoe'):
        if art=='spill':
            label(360,456,'A messy accident',36,b)
            for j in range(6):
                t=(u*2+j/6)%1
                circle(338+27*math.sin(j*4),512+145*t*t,5+j,b)
        else:
            label(360,474,'... into my shoe.',47,a)
        off=12*wave
        d.polygon(pts((178,582+off,262,582+off,289,621+off,347,586+off,437,649+off,529,669+off,552,723+off,166,723+off)),fill=a)
        rect(159,706+off,401,32,fg)
        for j in range(3):
            line(339+j*27,602+j*18+off,313+j*27,639+j*18+off,bg,9)
        circle(226,659+off,21,b)
    else:
        for j in range(12):
            t=(j/12+u*.22)*math.tau
            x,y=360+226*math.cos(t),600+166*math.sin(t)
            line(360,600,x,y,'#485270')
            circle(x,y,9+6*math.sin(t*3+u*6),a if j%3 else b)
        rect(144,549,432,102,a,42)
        label(360,600,scene.get('keyword','IDEA'),43,bg,388)
    words=scene['line'].split()
    rows=[]
    for word in words:
        if not rows or font(round(39*s),True).getlength(rows[-1]+' '+word)>575*s:
            rows.append(word)
        else:
            rows[-1]+=' '+word
    for j,row in enumerate(rows):
        label(350,984+(j-(len(rows)-1)/2)*54,row,39,a if j==len(rows)-1 else fg,580)
    return im
