"""Side 2 built again on an empty sheet, one row at a time with the owner; only agreed sections are listed. usage: page3.py out.html [drawings to draw again]"""
from page2 import *
def s06():
    M=(X[5],245.9,CW,61)
    return part('m31',lambda o:m31(o,*M)[0])+label(M[0],M[1]+M[3]+3.9,'1931',7.6,RED,sp=.01,a='start'),sec('06',X[5],167.8)
AGREED=[s06]
if __name__=='__main__':
    r=[g() for g in AGREED]; write(''.join(a for a,_ in r),''.join(b for _,b in r))
