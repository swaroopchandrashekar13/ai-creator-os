import cv2, numpy as np
d='cap/'
box={'leak1':(62,62,1770,1140),'leak2':(60,70,1755,1160),'leak3':(8,8,1870,1240),'leak4':(108,108,1765,1220)}
im={n:cv2.imread(d+n+'.png') for n in box}
def mask(n):
    m=np.zeros(im[n].shape[:2],np.uint8); x0,y0,x1,y1=box[n]; m[y0:y1,x0:x1]=255; return m
sf=cv2.SIFT_create(9000,contrastThreshold=.015); cl=cv2.createCLAHE(3,(8,8))
F={n:sf.detectAndCompute(cl.apply(cv2.cvtColor(im[n],cv2.COLOR_BGR2GRAY)),mask(n)) for n in box}
def fit(a,b):
    m=cv2.BFMatcher().knnMatch(F[a][1],F[b][1],k=2); g=[x for x,y in m if x.distance<.78*y.distance]
    p=np.float32([F[a][0][x.queryIdx].pt for x in g]); q=np.float32([F[b][0][x.trainIdx].pt for x in g])
    H,k=cv2.findHomography(p,q,cv2.RANSAC,6.0,maxIters=20000); print(a,'->',b,len(g),int(k.sum())); 
    if k.sum()>8:
        print('   spread',np.ptp(q[k.ravel()>0],0), 'H',np.round(H,4).tolist())
    return H,int(k.sum())
H={}
for a in box:
    for b in box:
        if a<b: H[a,b]=fit(a,b)
np.save('H.npy',{k:v for k,v in H.items()},allow_pickle=True)
