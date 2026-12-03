import cv2,numpy as np
def inter(h,v):
    (y0,s,x0),(x1,t,y1)=h,v
    A=np.array([[-s,1],[1,-t]]);b=np.array([y0-s*x0,x1-t*y1]);return list(np.linalg.solve(A,b))
def process(src,out,top,bot,left,right,flat,box=None,ks=101):
    im=cv2.imread(src)
    g=im[:,:,2].astype(np.float32)*0.8+im[:,:,1].astype(np.float32)*0.2
    if flat:
        bg=cv2.morphologyEx(g,cv2.MORPH_CLOSE,np.ones((ks,ks)));bg=cv2.GaussianBlur(bg,(0,0),ks/2)
        g=g/bg*235
    q=np.float32([inter(top,left),inter(top,right),inter(bot,right),inter(bot,left)])
    W=np.mean([q[1][0]-q[0][0],q[2][0]-q[3][0]]);Hh=np.mean([q[3][1]-q[0][1],q[2][1]-q[1][1]])
    M=cv2.getPerspectiveTransform(q,np.float32([[0,0],[W,0],[W,Hh],[0,Hh]]))
    h,w=g.shape;c=cv2.perspectiveTransform(np.float32([[[0,0],[w,0],[w,h],[0,h]]]),M)[0]
    x0,y0=c.min(0);T=np.array([[1,0,-x0],[0,1,-y0],[0,0,1]])@M
    ow,oh=int(c[:,0].max()-x0),int(c[:,1].max()-y0)
    paper=np.percentile(g,90)
    wp=cv2.warpPerspective(g,T,(ow,oh),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=float(paper))
    if box: wp=box(wp)
    lo,hi=np.percentile(wp,0.5),np.percentile(wp,85)
    n=np.clip((wp-lo)/(hi-lo),0,1)
    n=(n*255).astype(np.uint8)
    n=cv2.fastNlMeansDenoising(n,None,4,7,21)
    bl=cv2.GaussianBlur(n,(0,0),1.2);n=cv2.addWeighted(n,1.35,bl,-0.35,0)
    cv2.imwrite(out,n,[cv2.IMWRITE_JPEG_QUALITY,95]);print(out,n.shape)
o='/home/user/pruebaclaude/fotos_bn/'
process('images/3.webp',o+'el_chasco_portada_bn.jpg',(400,0,0),(1800,0,0),(40,-0.0262,1200),(1462,0.0192,1000),True,
        box=lambda a:a[10:-10, :int(a.shape[1]*0.915)])
process('images/4.webp',o+'mi_tienda_ilustracion_bn.jpg',(66,0.0244,665),(1903,0.0,300),(24,-0.0577,1540),(1195,-0.0227,1400),True,ks=301,
        box=lambda a:a[30:-30,40:-40])
