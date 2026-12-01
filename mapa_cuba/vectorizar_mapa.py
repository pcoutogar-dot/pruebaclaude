import cv2,numpy as np,sys
img=cv2.imread(sys.argv[1]); out=sys.argv[2]
x0,y0,x1,y1=14,22,730,500            # map sheet only (no colour chart / label)
img=img[y0:y1,x0:x1]
S=4
big=cv2.resize(img,None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC)
big=cv2.bilateralFilter(big,9,40,9)
hsv=cv2.cvtColor(big,cv2.COLOR_BGR2HSV).astype(int)
H,Sa,V=hsv[...,0],hsv[...,1],hsv[...,2]
b,g,r=[big[...,i].astype(int) for i in range(3)]
# paper colour
paper=np.median(img.reshape(-1,3),axis=0)
# masks
green=((H>=22)&(H<=45)&(Sa>45)&(V>70)&(V<235)).astype(np.uint8)*255
gray=cv2.cvtColor(big,cv2.COLOR_BGR2GRAY).astype(int)
bg=cv2.medianBlur(cv2.cvtColor(big,cv2.COLOR_BGR2GRAY),61).astype(int)
yy,xx=np.mgrid[0:big.shape[0],0:big.shape[1]]
X=xx/S+x0; Y=yy/S+y0
# watermark band: line (230,545)->(665,155) in original px
ax,ay,bx,by=230,545,665,155
dist=np.abs((by-ay)*X-(bx-ax)*Y+bx*ay-by*ax)/np.hypot(by-ay,bx-ax)
band=dist<26
ink=(((bg-gray)>38)&(~band|((Sa>60)&(H>=8)&(H<=30)&((bg-gray)>55)))&(gray<175)&~((H>=22)&(H<=45)&(Sa>70)&(V>110))).astype(np.uint8)*255
lab=cv2.cvtColor(big,cv2.COLOR_BGR2LAB).astype(int)
red=((lab[...,1]>140)&(Sa>40)&(r-g>18)&~band).astype(np.uint8)*255
def clean(m,o,c,minarea):
    k=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
    if c: m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,k(c))
    if o: m=cv2.morphologyEx(m,cv2.MORPH_OPEN,k(o))
    n,l,st,_=cv2.connectedComponentsWithStats(m,8)
    keep=np.zeros(n,bool); keep[1:]=st[1:,4]>=minarea
    return (keep[l]*255).astype(np.uint8)
green=clean(green,5,9,900)
ink=clean(ink,0,0,60)
red=clean(red,3,7,200)
def paths(m,eps=0.8):
    cs,h=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)
    d=[]
    for c in cs:
        if len(c)<4: continue
        c=cv2.approxPolyDP(c,eps,True).reshape(-1,2)/S
        if len(c)<3: continue
        d.append('M'+' '.join(f'{x:.1f},{y:.1f}' for x,y in c)+'Z')
    return ' '.join(d)
def col(m):
    px=big[m>0]; c=np.median(px,axis=0) if len(px) else [0,0,0]
    return '#%02x%02x%02x'%(int(c[2]),int(c[1]),int(c[0]))
W,Hh=x1-x0,y1-y0
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {Hh}" width="{W*2}" height="{Hh*2}">
<title>Plano de la Isla de Cuba (MPD,15,054) – vectorización</title>
<rect width="{W}" height="{Hh}" fill="#{int(paper[2]):02x}{int(paper[1]):02x}{int(paper[0]):02x}"/>
<g id="tierra"><path fill="{col(green)}" fill-rule="evenodd" d="{paths(green,1.0)}"/></g>
<g id="islotes-rojos"><path fill="#a8484c" fill-rule="evenodd" d="{paths(red,0.8)}"/></g>
<g id="tinta"><path fill="{col(ink)}" fill-rule="evenodd" d="{paths(ink,0.6)}"/></g>
</svg>'''
open(out,'w').write(svg)
cv2.imwrite('m_green.png',green);cv2.imwrite('m_ink.png',ink);cv2.imwrite('m_red.png',red)
print(len(svg))
