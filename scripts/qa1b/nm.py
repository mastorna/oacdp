import json,sys
M=json.load(open('q63/names.json')); import glob
S={int(f[-8:-5]):json.load(open(f))['slug'] for f in glob.glob('drawings/pdf-*.json')}
n=int(sys.argv[1]); m=M.get(S[n],{}); print(n,S[n],' | '.join(f"{k} {m.get(k.replace('_',' '),m.get(k.replace('_',''),'?'))}" for k in sys.argv[2:]))
