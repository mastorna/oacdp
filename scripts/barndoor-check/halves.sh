for n in "$@"; do f=$(ls bd-pages/$(printf %03d $n).*); [ -f /tmp/bd/$n.png ] || python3 -c "import cv2;cv2.imwrite('/tmp/bd/$n.png',cv2.imread('$f'))"
v4/bin/python - $n <<'P'
import cv2,sys,subprocess
n=sys.argv[1]; h,w=cv2.imread(f'/tmp/bd/{n}.png').shape[:2]; c=w//2
ink=cv2.imread(f'/tmp/bd/{n}.png',0)
s=min(1990/h,1990/(c+60),1.3)
for o,a,b in(('L',0,c+60),('R',c-60,w)): subprocess.run(['v4/bin/python','gv.py',n,str(a),'0',str(b),str(h),f'/tmp/bd/{n}{o}.png',f'{s:.3f}'],check=True)
print(n,w,h,round(s,3))
P
done
