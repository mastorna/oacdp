rows = [
("9","211 141 111","Clutch cover for 211 141 025 A","1","34-, 42-, 44 bhp"),
("10","211 141 111 A","Clutch cover for 211 141 025 B","1","34-, 42-, 44 bhp"),
("–","211 141 111 B","Clutch cover for 211 141 025 C","1","34-, 42-, 44 bhp"),
("11","211 141 113","Pin – Clutch cover for 211 141 025 B","3","34-, 42-, 44 bhp"),
("12","211 141 115","Bush – Pin for 211 141 025 B","3","34-, 42-, 44 bhp"),
("13","111 141 117","Clutch pressure plate for 211 141 025","1","25-, 30-, 34 bhp"),
("14","111 141 117 B","Clutch pressure plate for 211 141 025 D","1","25-, 30-, 34 bhp"),
("15","211 141 117","Clutch pressure plate for 211 141 025 A","1","34-, 42-, 44 bhp"),
("16","211 141 117 B","Clutch pressure plate for 211 141 025 B","1","34-, 42-, 44 bhp"),
("–","211 141 117 C","Clutch pressure plate for 211 141 025 C","1","34-, 42-, 44 bhp"),
("17","211 141 119 A","Washer – Bolt for 211 141 025 B","3","34-, 42-, 44 bhp"),
("18","211 141 121","Concave washer – Bolt for 211 141 025 B","6","34-, 42-, 44 bhp"),
("19","111 141 125 A","Clutch release ring for 211 141 025","1","25-, 30-, 34 bhp"),
("20","111 141 125 B","Clutch release ring for 211 141 025/C","1","25-, 30-, 34 bhp"),
("21","113 141 125","Clutch release ring for 211 141 025 A","1","34-, 42-, 44 bhp"),
("22","211 141 125 A","Clutch release ring for 211 141 025 B","1","34-, 42-, 44 bhp"),
("–","211 141 125 B","Clutch release ring for 211 141 025 B","1","34-, 42-, 44 bhp"),
("23","111 141 129","Clutch release lever for 211 141 025","3","25-, 30-, 34 bhp"),
("24","111 141 129 B","Clutch release lever for 211 141 025 D","3","25-, 30-, 34 bhp"),
("25","211 141 129","Clutch release lever for 211 141 025 A","3","34-, 42-, 44 bhp"),
("26","211 141 129 A","Clutch release lever for 211 141 025 B","3","34-, 42-, 44 bhp"),
("–","211 141 129 B","Clutch release lever for 211 141 025 C","3","34-, 42-, 44 bhp"),
]
out=['page: 130','footer_page: "1-108"','footer_illustration: "8"','rows:']
for k,p,d,q,t in rows:
    out += [f'  - key: "{k}"',f'    part_no: "{p}"',f'    description: "{d}"','    more: []',f'    qty: "{q}"',f'    type_model: "{t}"','    unsure: ""']
open('/tmp/tr/out/p130.yml','w').write('\n'.join(out)+'\n')
