"""The photographs of the Teton film, from the captured scans: borders cut off, and the four of the growing hole laid on one another."""
import cv2, numpy as np
d='cap/'; out='/home/claude/swaroopchandrashekar13/cos-flagship/backend/creator_os/photo_doc/films/teton/photos/'
J=lambda n,i,q=93: cv2.imwrite(out+n+'.jpg',i,[cv2.IMWRITE_JPEG_QUALITY,q])
im={n:cv2.imread(d+n+'.png') for n in ('leak1','leak2','leak3','leak4','breach','after','rexburg','build','aerial','p51a','p51b','p67','p69','p52')}
H=np.load('H.npy',allow_pickle=True).item()
S,ox,oy=1.3,300,-110; T=np.float64([[S,0,-S*ox],[0,S,-S*oy],[0,0,1]]); size=(int(1690*S),int(1280*S))
box={'leak1':(66,66,1766,1136),'leak2':(62,74,1752,1156),'leak3':(10,12,1866,1236),'leak4':(110,112,1762,1216)}
M={'leak1':np.float64([[.9,0,390],[0,.9,-31],[0,0,1]]),'leak2':np.eye(3),'leak3':np.linalg.inv(H['leak2','leak3'][0]),'leak4':np.linalg.inv(H['leak2','leak4'][0])}
W={}; C={}
for n in box:
    x0,y0,x1,y1=box[n]; m=np.zeros(im[n].shape[:2],np.uint8); m[y0:y1,x0:x1]=255
    W[n]=cv2.warpPerspective(im[n],T@M[n],size,flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); C[n]=cv2.warpPerspective(m,T@M[n],size,flags=cv2.INTER_NEAREST)
# the same patch of the dam, untouched in all four, gets the same colour in all four
px=lambda x,y:(int((x-ox)*S),int((y-oy)*S)); a,b=px(1420,150),px(1700,330)
ref=np.float32([W[n][a[1]:b[1],a[0]:b[0]].reshape(-1,3).mean(0) for n in box]); goal=np.float32([139,163,184]); print(np.round(ref,1).tolist(),goal)
for n,r in zip(box,ref):
    g=np.clip(1+(goal/r-1)*.9,.8,1.25); w=np.clip(W[n].astype(np.float32)*g,0,255).astype(np.uint8); w[C[n]==0]=0; J('hole'+n[-1],w)
    ys,xs=np.where(C[n]>0); print(n,'covers canvas x',xs.min(),xs.max(),'y',ys.min(),ys.max())
J('breach',np.clip(im['breach'][84:1470,48:1436].astype(np.float32)*np.float32([1.06,.985,.955]),0,255).astype(np.uint8)); J('after',im['after'][44:1312,70:1700]); J('rexburg',im['rexburg'][366:1366,120:1224]); J('build',np.clip(im['build'][40:1512,42:1520].astype(np.float32)*np.float32([1.03,1.05,.95]),0,255).astype(np.uint8)); J('aerial',im['aerial'][92:1336,44:1590])
q=im['p51a'],im['p51b']; k=min(range(2,14),key=lambda k:np.abs(q[0][-k:].astype(int)-q[1][:k].astype(int)).mean()); J('page51',np.vstack([q[0],q[1][k:]])); J('page67',im['p67']); J('page69',im['p69']); J('page52',im['p52'])
L=[cv2.resize(cv2.imread(out+f'hole{k}.jpg'),(880,666)) for k in (1,2,3,4)]; cv2.imwrite('look.jpg',np.vstack([np.hstack(L[:2]),np.hstack(L[2:])]))
