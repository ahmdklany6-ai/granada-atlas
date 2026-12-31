"""Side 2 built again on an empty sheet, one row at a time with the owner; only agreed sections are listed. usage: page3.py out.html [drawings to draw again]"""
from page2 import *
mv=lambda g,dx,dy:f'<g transform="translate({f(dx)},{f(dy)})">{g}</g>'
def s06(top=7.7):
    """text in the last column, the map of the old survey sheets (1895-1920) in the column left of it"""
    M=(X[5],245.9,CW,61); g=part('m95',lambda o:m95(o,*M)[0])+label(M[0],M[1]+M[3]+3.9,'1895–1920',7.6,RED,sp=.01,a='start')
    return mv(g,X[4]-X[5],top+.3-M[1]),sec('06',X[5],top)
TX['06'].update(en='The base began as a military airfield, opened in June&nbsp;1922. Before that, about 13 kilometres of roads crossed the land that is the base today.',
 he='הבסיס התחיל כשדה תעופה צבאי שנפתח ביוני 1922. לפני כן עברו כ־13 ק״מ של דרכים בשטח הבסיס של היום.',
 ar='بدأت القاعدة كمطار عسكري افتُتح في حزيران&nbsp;1922. وقبل ذلك كان نحو 13 كيلومترًا من الطرق يمر في أرض القاعدة الحالية.')
AX=dict(en='Five straight lines cross the city and meet at the cathedral. The buildings along them are marked in red. One line goes on over the fields and through Churriana to today’s air base.',
 he='חמישה קווים ישרים חוצים את העיר ונפגשים בקתדרלה. המבנים שלאורכם מסומנים באדום. קו אחד ממשיך מעל השדות, עובר בצ׳וריאנה ומגיע אל הבסיס האווירי של היום.',
 ar='خمسة خطوط مستقيمة تعبر المدينة وتلتقي عند الكاتدرائية. المباني الواقعة على طولها معلّمة بالأحمر. أحد الخطوط يمتد فوق الحقول ويمر بتشوريانا حتى القاعدة الجوية الحالية.')
def axmap(top=81):
    """the owner's axes map under 06, two columns wide, with its sentence below"""
    e,h,a=(f'<p class="{c}" dir="{r}" lang="{c}">{nb(AX[c])}</p>' for c,r in(('en','ltr'),('he','rtl'),('ar','rtl')))
    return mv(part('axes',axes),0,top-8),f'<div class="sec" style="left:{f(X[4])}mm;top:{f(top+151.7+3.6)}mm;width:146.77mm"><div class="two"><div>{e}</div><div>{h}{a}</div></div></div>'
def s07(top=7.7):
    """two columns: text, homes by decade, and the 1956 photo with only the homes of that time in red (pic56.py)"""
    y=top+55.8; h=146.77*5060/6120; g=clip('h56',X[2],y,146.77,h,f'<image href="file://{O}h56.jpg" x="{f(X[2])}" y="{f(y)}" width="146.77" height="{f(h)}" preserveAspectRatio="none"/>')
    fr=Frame(440060,4111740,6120/146.77,X[2],y,146.77,h); g+=part('base56',lambda o:f'<path d="{fr.area(base_of(o))}" fill="none" stroke="{BLK}" stroke-width=".35" stroke-linejoin="round"/>')
    return g+label(X[2],y+h+3.9,'1956',7.6,RED,sp=.01,a='start')+bars(X[2],top+48.6,CW,9.6),sec('07',X[2],top,146.77,True)
def s08(top=7.7):
    """two columns: text and the map of the ten busiest links with the borders of the five towns (links10.py)"""
    from links10 import links10
    y=top+60.4; h=146.77*5060/6120-4.6
    return part('links10',lambda o:links10(o,X[0],y,146.77,h))+label(X[0],y+h+3.9,'TRIPS A DAY',6.2,RED,a='start')+label(X[0]+17,y+h+3.9,'2020',7.6,RED,sp=.01,a='start'),sec('08',X[0],top,146.77,True)
AGREED=[s06,axmap,s07,s08]
if __name__=='__main__':
    r=[g() for g in AGREED]; write(''.join(a for a,_ in r),''.join(b for _,b in r))
