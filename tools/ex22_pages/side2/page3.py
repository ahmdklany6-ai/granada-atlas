"""Side 2 built again on an empty sheet, one row at a time with the owner; only agreed sections are listed. usage: page3.py out.html [drawings to draw again]"""
from page2 import *
mv=lambda g,dx,dy:f'<g transform="translate({f(dx)},{f(dy)})">{g}</g>'
def s06(top=7.7):
    """text in the last column, the 1931 map in the column left of it"""
    M=(X[5],245.9,CW,61); g=part('m31',lambda o:m31(o,*M)[0])+label(M[0],M[1]+M[3]+3.9,'1931',7.6,RED,sp=.01,a='start')
    return mv(g,X[4]-X[5],top+.3-M[1]),sec('06',X[5],top)
def axmap():
    """the owner's axes map, two columns wide, beside the 1931 map"""
    return mv(part('axes',axes),X[2]-X[4],0),''
AGREED=[s06,axmap]
if __name__=='__main__':
    r=[g() for g in AGREED]; write(''.join(a for a,_ in r),''.join(b for _,b in r))
