import json,sys
tot=[0,0,0]
for n in sys.argv[1:]:
    d=json.load(open('/home/claude/work/drawings/pdf-%03d.json'%int(n)));s=d['stats']
    print(n,s['keys_found'],'/',s['keys_in_list'],'shapes',s['shapes'])
    tot[0]+=s['keys_found'];tot[1]+=s['keys_in_list'];tot[2]+=s['shapes']
print('total',tot)
