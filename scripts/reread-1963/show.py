import json,sys
a,b=int(sys.argv[2]),int(sys.argv[3])
for i,r in enumerate(json.load(open(sys.argv[1])),1):
    if a<=i<=b: print(i,f"p{r['pdf_page']}",'|',(r['key_prefix'] or '')+str(r['key'] or '-'),r.get('also_keys') or '','|',r['part_no'],'|',r['description'],'|',str(r['applicability'] or '').replace('\n',' // '),'|',r['quantity'],'|',str(r['type_and_model'] or '').replace('\n',' // '),'|',(r['chassis_from'] or {}).get('seq',''),(r['chassis_to'] or {}).get('seq',''))
