import cv2,numpy as np,sys
g=cv2.imread('m_green.png',0)  # 4x scale, crop offset (14,22)
S=4; H,W=g.shape
k=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
m=cv2.morphologyEx(g,cv2.MORPH_CLOSE,k(int(sys.argv[1])))
def fillholes(x):
    ff=x.copy(); mk=np.zeros((x.shape[0]+2,x.shape[1]+2),np.uint8); cv2.floodFill(ff,mk,(0,0),255); return x|cv2.bitwise_not(ff)
big=fillholes(cv2.morphologyEx(g,cv2.MORPH_CLOSE,k(161)))
core=cv2.erode(big,k(70))
m=m|core
# fill holes: flood from border
ff=m.copy(); mask=np.zeros((H+2,W+2),np.uint8); cv2.floodFill(ff,mask,(0,0),255)
filled=m|cv2.bitwise_not(ff)
filled=cv2.morphologyEx(filled,cv2.MORPH_OPEN,k(9))
cs,_=cv2.findContours(filled,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
cs=[c for c in cs if cv2.contourArea(c)>4000]
d=[]
for c in cs:
    c=c.reshape(-1,2).astype(float)
    # light smoothing
    n=len(c); kk=7; c=np.array([c[[(i+j)%n for j in range(-kk,kk+1)]].mean(0) for i in range(n)])
    c=cv2.approxPolyDP(c.astype(np.float32).reshape(-1,1,2),1.2,True).reshape(-1,2)/S
    d.append('M'+' '.join(f'{x:.1f},{y:.1f}' for x,y in c)+'Z')
w,h=W//S,H//S
open(sys.argv[2],'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w*2}" height="{h*2}">\n<title>Contorno de Cuba (MPD,15,054)</title>\n<path d="{" ".join(d)}" fill="none" stroke="#000" stroke-width="1" stroke-linejoin="round"/>\n</svg>\n')
cv2.imwrite('filled.png',filled); print(len(cs))
