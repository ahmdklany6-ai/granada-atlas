"""the draft in greys: the paper is taken out with its own blurred picture"""
import os,cv2,numpy as np; S=os.environ['SIDE2_WORK'].rstrip('/')+'/'
im=cv2.imread(S+'old1800/draft31.png').astype(np.float32); g=im.min(2)*.35+cv2.cvtColor(im.astype(np.uint8),cv2.COLOR_BGR2GRAY)*.65
bg=cv2.morphologyEx(cv2.resize(g,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),cv2.MORPH_CLOSE,np.ones((25,25))); bg=cv2.resize(cv2.GaussianBlur(bg,(0,0),14),(g.shape[1],g.shape[0]))
v=np.clip((g/bg-.35)/(.93-.35),0,1); ink=np.array([0x1A,0x1B,0x1E],np.float32); o=ink+(255-ink)*v[...,None]; cv2.imwrite(S+'out/m31d.png',cv2.cvtColor(o.astype(np.uint8),cv2.COLOR_BGR2GRAY))
