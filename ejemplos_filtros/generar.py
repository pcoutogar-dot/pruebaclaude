import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
rng=np.random.default_rng(3)
src=cv2.imread('fotos_accidente_gardel/02_accidente_aereo_Medellin_AGN.jpg')
H,W=540,960
src=cv2.resize(src,(W,H))
# simular grabación mala: baja resolución + compresión + color raro
bad=cv2.resize(cv2.resize(src,(240,135)),(W,H),interpolation=cv2.INTER_NEAREST)
_,e=cv2.imencode('.jpg',bad,[cv2.IMWRITE_JPEG_QUALITY,12]);bad=cv2.imdecode(e,1)
bad=np.clip(bad.astype(float)*[0.9,1.05,1.15],0,255).astype(np.uint8)
f=lambda a:a.astype(np.float32) if a.dtype!=np.uint8 else a.astype(np.float32)/255
def gray(a): g=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY);return cv2.cvtColor(g,cv2.COLOR_GRAY2BGR)
def lowcon(a,lift=0.12,gain=0.8): return np.clip(f(a)*gain+lift,0,1)
def vign(a,s=0.55):
    y,x=np.mgrid[-1:1:H*1j,-1:1:W*1j];m=1-s*np.clip((x**2+y**2)/1.6,0,1)**1.3;return a*m[...,None]
def grain(a,amt=0.09,size=1.3):
    n=rng.normal(0,1,(H,W)).astype(np.float32);n=cv2.GaussianBlur(n,(0,0),size);n/=n.std();n*=0.45
    # overlay blend
    o=0.5+amt*n[...,None];return np.where(a<0.5,2*a*o,1-2*(1-a)*(1-o))
def sepia(a):
    g=a.mean(2,keepdims=True);return np.clip(g*np.array([0.72,0.88,1.05]),0,1)
def scratches(a):
    a=a.copy()
    for _ in range(5):
        x=int(rng.integers(0,W));w=1+int(rng.integers(0,2));a[:,x:x+w]=np.clip(a[:,x:x+w]+0.25,0,1)
    for _ in range(60):
        c=(int(rng.integers(0,W)),int(rng.integers(0,H)));r=int(rng.integers(1,4))
        col=(0.95,)*3 if rng.random()<0.5 else (0.05,)*3;cv2.circle(a,c,r,col,-1)
    for _ in range(4):
        p=[(int(rng.integers(0,W)),int(rng.integers(0,H)))];
        for _ in range(6): p.append((p[-1][0]+int(rng.integers(-25,25)),p[-1][1]+int(rng.integers(-25,25))))
        cv2.polylines(a,[np.array(p)],False,(0.9,0.9,0.9),1)
    return a*1.06
def soft(a,s=2.2): return cv2.GaussianBlur(a,(0,0),s)
def to8(a): return (np.clip(a,0,1)*255).astype(np.uint8)
v1=bad
v2=to8(vign(lowcon(gray(bad))))
v3=to8(grain(vign(lowcon(sepia(f(soft(bad,1.5))),0.08,0.85),0.5),0.12))
v4=to8(scratches(grain(vign(lowcon(gray(soft(bad,1.8)))),0.13)))
# 5: centro nítido, bordes desenfocados + grano
y,x=np.mgrid[-1:1:H*1j,-1:1:W*1j];m=np.clip(((x/0.75)**2+(y/0.8)**2-0.5)/0.6,0,1)[...,None]
b=f(soft(bad,1.2));bb=f(cv2.GaussianBlur(bad,(0,0),9));v5=to8(grain(vign(lowcon(gray(to8(b*(1-m)+bb*m)),0.1,0.85),0.45),0.1))
# 6: pequeño con marco super8 sobre fondo negro con grano
bg=np.full((H,W,3),0.06,np.float32);bg=grain(bg,0.25,1.0)
iw,ih=600,338;small=cv2.resize(f(to8(grain(lowcon(sepia(f(soft(bad,1.3)))),0.1))),(iw,ih))
mask=np.zeros((ih,iw),np.uint8);cv2.rectangle(mask,(18,18),(iw-18,ih-18),255,-1);mask=cv2.GaussianBlur(mask,(0,0),9).astype(np.float32)/255
x0,y0=(W-iw)//2,(H-ih)//2;roi=bg[y0:y0+ih,x0:x0+iw];bg[y0:y0+ih,x0:x0+iw]=roi*(1-mask[...,None])+small*mask[...,None]
for yy in range(y0-10,y0+ih,62):  # perforaciones
    cv2.rectangle(bg,(x0-45,yy+15),(x0-25,yy+40),(0.75,0.75,0.72),-1)
v6=to8(bg)
labs=['1 · Original (mala calidad)','2 · B/N + contraste bajo + viñeta','3 · Sepia + grano + viñeta',
      '4 · B/N + grano + polvo y rayas','5 · Bordes desenfocados + grano','6 · Reducido con marco Super 8']
tiles=[]
try: font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',26)
except: font=ImageFont.load_default()
for im,l in zip([v1,v2,v3,v4,v5,v6],labs):
    p=Image.fromarray(cv2.cvtColor(im,cv2.COLOR_BGR2RGB));d=ImageDraw.Draw(p)
    d.rectangle([0,0,W,46],fill=(0,0,0));d.text((14,9),l,fill=(255,255,255),font=font);tiles.append(np.array(p))
    p.save(f'ejemplos_filtros/{l[0]}.jpg',quality=92)
g=np.vstack([np.hstack(tiles[i:i+2]) for i in range(0,6,2)])
Image.fromarray(g).save('ejemplos_filtros/comparativa.jpg',quality=90)
