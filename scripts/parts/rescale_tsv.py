# Scale the positions in a tesseract TSV file: rescale_tsv.py IN OUT FACTOR
import sys
src,dst,f=sys.argv[1],sys.argv[2],float(sys.argv[3])
out=[]
for i,l in enumerate(open(src,encoding='utf-8',errors='replace')):
    p=l.rstrip('\n').split('\t')
    if i>0 and len(p)>=12:
        for j in (6,7,8,9): p[j]=str(int(round(int(p[j])*f)))
    out.append('\t'.join(p))
open(dst,'w',encoding='utf-8').write('\n'.join(out)+'\n')
