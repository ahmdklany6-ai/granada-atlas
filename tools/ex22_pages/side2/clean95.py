"""The old map without what was drawn in when the land was given for the airfield (August 1921): the handwritten and the printed word Aerodromo, the small aeroplane
and the road round the airfield. Those marks stand on the plan of 1920 only; the map on the sheet shows the land before the base. usage: clean95.py      (SIDE2_WORK = work folder)"""
import os,numpy as np,cv2
S=os.environ['SIDE2_WORK'].rstrip('/')+'/'; im=cv2.imread(S+'out/m95.png',0); k=im.shape[1]/4200; P=lambda L:np.round([[(e-440800)*k,(4111500-n)*k] for e,n in L]).astype(np.int32)
AREAS=[[(443466,4110306),(443806,4110316),(443788,4110214),(443466,4110246)],[(443868,4110366),(443962,4110340),(443962,4110312),(443943,4110262),(443818,4110248),(443818,4110290),(443868,4110306)]]
ROAD=[[(443683,4109976),(443690,4109986),(443696,4110016),(443729,4110105),(443760,4110196),(443793,4110292),(443813,4110344),(443822,4110358),(443835,4110367),(443880,4110374),(443927,4110380),(443985,4110389),(444040,4110397),(444057,4110400)],[(443827,4110366),(443843,4110410),(443856,4110450)]]
m=np.zeros_like(im); [cv2.fillPoly(m,[P(a)],255) for a in AREAS]; [cv2.polylines(m,[P(r)],False,255,int(round(27*k))) for r in ROAD]
out=im.copy(); out[m>0]=255; cv2.imwrite(S+'out/m95n.png',out); print('cleaned',int((im[m>0]<200).sum()),'dark pixels')
