import numpy as np
from PIL import Image
from scipy import ndimage
im=np.array(Image.open('/tmp/bd/80.png').convert('L'))
s=2338/2278
L={'15':(557,380),'13':(627,380),'12':(697,381),'14':(771,382),'3':(1024,383),'2':(1085,385),'26':(2012,600),'25':(1970,630),'23':(1916,671),'24':(1868,707),'27':(1820,741),'28':(1758,786),'22':(1699,829),'21':(1557,934),'20':(205,999),'19':(287,999),'18':(394,999),'8':(474,1002),'5':(586,1001),'4':(906,1006),'7':(1008,1002),'9':(1076,1001),'10':(1163,1007),'11':(1228,1005),'6':(1302,1004),'16':(1394,1007),'17':(1465,1008),'1':(1392,1191)}
for k,(x,y) in L.items():
    x=int(x*s);y=int(y*s);r=30
    w=im[y-r:y+r,x-r:x+r]<90
    lab,n=ndimage.label(w)
    boxes=[]
    for sl in ndimage.find_objects(lab):
        h=sl[0].stop-sl[0].start; ww=sl[1].stop-sl[1].start
        if 8<=h<=30 and ww<=25: boxes.append((sl[1].start,sl[0].start,sl[1].stop,sl[0].stop))
    if boxes:
        x0=min(b[0] for b in boxes);y0=min(b[1] for b in boxes);x1=max(b[2] for b in boxes);y1=max(b[3] for b in boxes)
        print(k,x-r+(x0+x1)//2,y-r+(y0+y1)//2,len(boxes),(x1-x0,y1-y0))
    else: print(k,'none',x,y)
