# gridded crop of a drawing: gv.py PAGE x0 y0 x1 y1 OUT [scale]
import sys,cv2,numpy as np
n,x0,y0,x1,y1=map(int,sys.argv[1:6]); out=sys.argv[6]; s=float(sys.argv[7]) if len(sys.argv)>7 else 2
g=cv2.imread(f'/tmp/bd/{n}.png',0)
bg=cv2.resize(cv2.GaussianBlur(cv2.resize(g,None,fx=.25,fy=.25),(0,0),12),(g.shape[1],g.shape[0]))
g=cv2.divide(g,bg,scale=255)[y0:y1,x0:x1]
c=cv2.cvtColor(cv2.resize(g,None,fx=s,fy=s,interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC),cv2.COLOR_GRAY2BGR)
for x in range((x0//50+1)*50,x1,50):
    X=int((x-x0)*s); m=x%100==0; cv2.line(c,(X,0),(X,c.shape[0]),(255,190,120) if m else (240,225,205),1)
    if m: cv2.putText(c,str(x),(X+2,12),0,.45,(200,0,0),1)
for y in range((y0//50+1)*50,y1,50):
    Y=int((y-y0)*s); m=y%100==0; cv2.line(c,(0,Y),(c.shape[1],Y),(255,190,120) if m else (240,225,205),1)
    if m: cv2.putText(c,str(y),(2,Y-2),0,.45,(200,0,0),1)
cv2.imwrite(out,c)
