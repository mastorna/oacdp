import json,re
OUT=[]
MON=dict(Jan='January',Feb='February',Mar='March',Apr='April',May='May',June='June',July='July',Aug='August',Sept='September',Oct='October',Nov='November',Dec='December')
def D(s):
    p=s.split(); return ' '.join(p[:-2]+[MON[p[-2]],'19'+p[-1]])
def link(pg):
    l,n=pg.split(); n=int(n); b='progref4061' if n<200 else 'progref6268'
    return f'{b}-p/{l.lower()}{(n%200+1)//2:03d}.html' if n!=200 else 1/0
def q(s): return json.dumps(s,ensure_ascii=False)
def C(what,now,was,pg,date=None,ch=None): return (what,now,was,pg,date,ch)
def E(part,rows,**kw):
    o=[f'- part: {q(part)}','  rows:']
    for r in rows: o.append('    - ['+', '.join([r[0]]+[q(x) for x in r[1:]])+']')
    o.append('  versions:')
    for pn,v in kw['v'].items():
        o.append(f'    {q(pn)}:')
        if v.get('since'): d,c=v['since']; o.append(f'      since: {{date: {q(D(d))}, chassis: {q(c)}}}')
        if v.get('note'): o.append(f'      note: {q(v["note"])}')
        o.append('      changes:')
        for w,n,was,pg,d,ch in v['ch']:
            it=[f'what: {q(w)}',f'now: {q(n)}']+([f'was: {q(was)}'] if was else [])+([f'date: {q(D(d))}',f'chassis: {q(ch)}'] if d else [])+[f'page: {q(pg)}',f'link: {link(pg)}']
            o.append('        - {'+', '.join(it)+'}')
        if v.get('check'): o.append(f'      check: {q(v["check"])}')
    OUT.append('\n'.join(o))
def V(since=None,ch=(),note=None,check=None): return dict(since=since,ch=list(ch),note=note,check=check)
MAR55=('1 Mar 55','20-117 902'); AUG63=('5 Aug 63','1 144 303')
PL='The parts list puts this change at chassis 1 144 282, 21 numbers earlier.'
i=lambda s,*p:[(s,)+((x,) if isinstance(x,str) else x) for x in p]
# --- rear axle (ill30) ---
E('Torsion bar, rear',i('ill30','211 511 111','211 511 113'),v={'211 511 113':V(MAR55,[C('Diameter','29 mm','30 mm','H 22')],'The parts list also gives a new length: 590 mm, was 553 mm.')})
E('Torsion bar, rear, ambulance',i('ill30','271 511 113'),v={'271 511 113':V(('24 Feb 61','736 388'),[C('Diameter, ambulance only','26 mm',None,'H 38'),C('Marking','a blue ring',None,'H 38'),C('Spring plate setting','25° ± 20′',None,'H 38')])})
E('Spring plate, rear',i('ill30','211 511 205','211 511 205 A'),v={
 '211 511 205':V(None,[C('Setting','4–5°','5–6°','H 7','5 Jan 51','20-008 308')]),
 '211 511 205 A':V(MAR55,[C('Setting','20° ± 30′','4° 30′ ± 30′','H 22'),C('Setting, ambulance','18° 40′ ± 20′','20° ± 30′','H 31','22 Dec 58','420 574'),C('Setting, fire truck','21° 30′ ± 20′','20° ± 30′','H 31','5 Jan 59','425 461'),C('Fixing bolts','secured with spring washers','lock plates','H 205','6 Nov 63','1 197 853')],'VW gives the new setting, but doesn’t say how the plate itself changed.')})
E('Shock absorber, rear',[('bt18','211 513 037'),('bt18','211 513 038'),('ill30','211 513 037'),('ill30','211 513 038'),('ill30','211 513 031 B'),('ill30','211 513 031 F')],v={
 '211 513 037':V(None,[C('Action','works in both directions','one direction','H 6','5 Aug 50','20-001 461')]),
 '211 513 038':V(None,[C('Action','works in both directions','one direction','H 6','5 Aug 50','20-001 461')]),
 '211 513 031 B':V(MAR55,[C('Type','telescopic, the same for both sides','lever type, left and right','H 22'),C('Boge make','TP x 291','T 27 x 130','H 24','28 May 56','183 325'),C('Boge make','S 26 L x 130','Tdz 26 x 130','H 24','2 Aug 56','191 842')]),
 '211 513 031 F':V(('2 Aug 65','216 000 001'),[C('Use','the same shock absorber front and rear, with a green mark',None,'H 208'),C('Length pressed together','257 mm','260 mm','H 208')],'These are the Fichtel & Sachs ones. Boge followed on 20 August 1965, from chassis 216 014 610.')})
E('Rear axle shaft',[('bt18','211 501 127'),('ill30','211 501 201')],v={'211 501 201':V(None,[C('Clearance at the flat end','0.095–0.302 mm','0.05–0.230 mm','H 29','30 Jan 58','325 101'),C('Flat end','with a ball and spring in one narrow side',None,'H 36','1 Apr 60','589 709'),C('Ball and spring','no longer fitted; shaft and differential gear are matched to each other',None,'H 206','16 Apr 64','1 285 367')],'VW doesn’t say when or why the number changed.')})
G='The gear on the axle shaft and this shaft work as a pair. The parts list says: up to chassis 469 505, fit this shaft only together with gear 211 501 261 A.'
E('Driven gear and shaft (25 teeth)',i('ill30','211 501 267 D','211 501 267 B',('211 501 267 L','from Chassis No. 1 144 282 up to 215 036 650')) if False else [('ill30','211 501 267 D'),('ill30','211 501 267 B'),('ill30','211 501 267 L','Driven gear and shaft (25 teeth) from')],v={
 '211 501 267 D':V(None,[C('Strength of the steel','100–130 kg','80–110 kg','H 8','8 Jan 52','20-020 353'),C('Gear, outside diameter','95.15 mm','96.7 mm','H 15','18 Aug 53','20-058 669'),C('Fit of the brake drum','without play',None,'H 21','6 Aug 54','20-091 756')]),
 '211 501 267 B':V(MAR55,[C('Shaft','80 mm long','48 mm','H 22'),C('Reduction gears','25 and 18 teeth','21 and 15','H 32','19 May 59','469 447')],check=G),
 '211 501 267 L':V(AUG63,[C('Shaft','35 mm diameter','30 mm','H 204'),C('Bearing','roller bearing','ball bearing','H 204')],PL)})
for t,a,b in(('24 teeth, option','211 501 267 H','211 501 267 K'),('27 teeth, mountain ratio','211 501 267 C','211 501 267 M')):
    v={b:V(AUG63,[C('Shaft','35 mm diameter','30 mm','H 204'),C('Bearing','roller bearing','ball bearing','H 204')],PL)}
    if a.endswith('H'): v={a:V(('7 Jan 63','1 041 014'),[C('Reduction gear ratio','1.26 : 1',None,'H 203'),C('Splines for the brake drum','10 mm longer',None,'H 203')],'Only for buses built with option M 216 (the 1500 engine).'),**v}
    E(f'Driven gear and shaft ({t})',[('ill30',a),('ill30',b)],v=v)
for side,b0,n0,n1,n2 in(('left','211 503 101','211 501 235','211 501 237 A','211 501 237 D'),('right','211 503 102','211 501 236','211 501 238 A','211 501 238 D')):
    E(f'Housing, reduction gear, {side}',[('bt18',b0),('ill30',n0),('ill30',n1),('ill30',n2)],v={n2:V(('7 Jan 63','1 041 014'),[C('Mounting for the back plate and wheel cylinder','changed',None,'H 203')],'First only with option M 216 (the 1500 engine), then on every bus from 5 August 1963.')})
SH=lambda:V(AUG63,[C('The shaft it fits','35 mm diameter','30 mm','H 204')],PL)
E('Spacer, rear wheel bearing, inner',[('bt18','501 351'),('ill30','111 501 281'),('ill30','211 501 281 B')],v={'211 501 281 B':SH()})
E('Spacer, rear wheel bearing, outer',[('bt18','501 359 a'),('ill30','111 501 303 A'),('ill30','211 501 303')],v={
 '111 501 303 A':V(None,[C('Outside diameter','44.5 mm','44.0 mm','H 14','2 June 53','20-053 497'),C('Working surface','induction-hardened','case-hardened','H 18','23 Dec 53','20-069 834')],check='VW’s list says only “spacer for rear wheel bearing”. We put these two changes on the outer spacer because the oil seal runs on it.'),
 '211 501 303':SH()})
E('Gasket between spacer and rear wheel bearing',[('bt18','501 361'),('ill30','111 501 296')],v={'111 501 296':V(None,[C('Material','spring steel','steel','H 20','18 May 54','20-088 508'),C('Diameter','45 mm','58 mm','H 20','18 May 54','20-088 508')],'VW calls it a washer in its list of changes and a gasket in the parts list.')})
E('Dust sleeve, rear axle tube (split type)',i('ill30','111 501 153 A','111 501 153 B'),v={'111 501 153 B':V(('Jan 61','738 501'),[C('End at the axle tube retainer','89 mm diameter','85 mm','H 38')])})
for t,a in(('0.20 mm','111 501 131'),('0.10 mm','111 501 133')):
    E(f'Gasket {t}, rear axle tube retainer',i('ill30',a,a+' A'),v={a+' A':V(('9 Mar 67','217 102 705'),[C('Seal at the retainer','an O-ring','paper gaskets','H 213')])})
# --- differential (ill31) ---
E('Differential housing',[('bt19','517 121'),('ill31','111 517 121 A'),('ill31','113 517 121 C'),('ill31','113 517 121 D')],v={'113 517 121 D':V(('28 Aug 61','819 556'),[C('Ring gear','held by 8 screws','6 screws','H 39'),C('Ring gear screws','self-locking','secured with wire','H 209','15 Sept 65','216 028 432')])})
E('Ring gear and drive pinion',[('ill31','113 517 143'),('ill31','311 517 143'),('ill31','211 517 143 A','M 215')],v={
 '113 517 143':V(None,[C('Teeth','8 : 33','7 : 31','H 36','1 June 60','614 456')],'VW had also fitted Gleason gears with 8 : 33 teeth since 14 October 1959, from chassis 520 000.'),
 '311 517 143':V(('28 Aug 61','819 556'),[C('Fixing','8 screws','6 screws','H 39')]),
 '211 517 143 A':V(None,[C('Teeth, 1-ton buses','8 : 35',None,'H 204','12 July 63','1 145 427')])})
E('Fulcrum plate, rear axle shaft',[('bt19','517 191'),('bt19','517 191 a'),('ill31','113 517 191','*')],v={'113 517 191':V(None,[C('Surface','copper-plated','not plated','H 24','26 Apr 56','178 400'),C('Curved side','slightly rounded along its length',None,'H 34','8 Dec 59','546 150'),C('Surface','phosphated and treated with molybdenum disulphide','copper-plated','H 39','28 Aug 61','819 556')])})
E('Gear, differential side',i('ill31','113 517 157'),v={'113 517 157':V(None,[C('Slot for the axle shaft','24.5 mm','22.5 mm','H 39','1 Sept 61','820 534')],check='The parts list gives the same number for both slots. Measure the slot.')})
E('Thrust washer, differential',i('ill31','113 517 167 B','113 517 167 C'),v={'113 517 167 B':V(('19 Oct 59','522 240'),[C('Thickness','3.2 mm','3.0 mm','H 34')]),'113 517 167 C':V(('15 Mar 60','584 155'),[C('Thickness','4 mm','3.2 mm','H 35'),C('Groove for the lock ring in the housing','0.8 mm further out',None,'H 35')])})
# --- synchromesh gears (ill26) ---
NB=('22 Mar 57','243 700')
E('Main drive shaft (synchromesh)',i('ill26','113 309 101 C','113 309 101 B'),v={'113 309 101 B':V(NB,[C('Rear bearing','needle bearing','ball bearing','H 27'),C('Pilot diameter','14.80–14.75 mm','14.91–14.88 mm','H 30','18 June 58','366 150')])})
E('Bearing, main drive shaft, front',[('bt15','305 333'),('ill26','113 309 123 A')],v={'113 309 123 A':V(None,[C('Type','self-aligning ball bearing','normal ball bearing','H 27','22 Mar 57','243 700'),C('Balls','0.5 mm larger',None,'H 31','26 Aug 58','383 299')])})
E('Bearing, main drive shaft, rear',[('bt15','301 317'),('ill26','111 307 125'),('ill26','113 309 125')],v={'113 309 125':V(NB,[C('Type','needle bearing','ball bearing','H 27')])})
E('Bearing, drive pinion, rear',i('ill26','111 307 219','113 309 219','113 309 219 A'),v={
 '111 307 219':V(('18 Mar 57','241 100'),[C('Roller bearing','111 307 219','N 25 852 1','H 27')]),
 '113 309 219':V(NB,[C('Type','needle bearing','roller bearing','H 27')]),
 '113 309 219 A':V(('28 June 58','366 002'),[C('Needles','23, and 2 mm longer','22','H 30'),C('Cage','steel, covered in plastic','aluminium','H 30')],check='VW lists this for about 800 buses, up to chassis 367 900, without a part number. That it is 219 A is our reading.')})
E('Pin, needle bearing on drive pinion',[('ill26','113 309 223'),('ill26','113 309 223 A','Needle bearing on drive pinion')],v={'113 309 223 A':V(('8 May 58','353 801'),[C('Bearing held by','a dowel pin, or a dowel pin with sleeve','a dowel pin and a lock pin','H 30')])})
E('Shaft, reverse sliding gear',i('ill26','113 309 515 A','113 309 515 B'),v={'113 309 515 B':V(NB,[C('For the lock pin','a groove','a bore','H 27')])})
CT='The parts list gives one number for all of these. Count the teeth before you order.'
E('Gear train, 3rd speed (synchromesh)',i('ill26','113 309 275 A'),v={'113 309 275 A':V(None,[C('Teeth','27 : 22','28 : 23','H 18','21 Dec 53','20-069 409'),C('Teeth','28 : 23','27 : 22','H 28','5 Sept 57','282 900')],check=CT)})
E('Gear train, 4th speed (synchromesh)',i('ill26','113 309 341 A'),v={'113 309 341 A':V(None,[C('Teeth','22 : 27','22 : 28','H 18','21 Dec 53','20-069 409'),C('Oil bore','left out','2.4 mm','H 26','7 Feb 57','232 522'),C('Teeth','23 : 28','22 : 27','H 28','5 Sept 57','282 900')],check=CT)})
E('Selector fork, 1st and 2nd speed (synchromesh)',i('ill26','113 309 551'),v={'113 309 551':V(None,[C('Sliding surfaces','continuous','2 separate surfaces','H 15','12 Aug 53','20-058 139')])})
E('Selector fork, 3rd and 4th speed (synchromesh)',i('ill26','113 309 561'),v={'113 309 561':V(None,[C('Sliding surfaces','continuous, with a stronger rib','2 separate surfaces','H 15','1 July 53','20-056 049')])})
E('Selector fork, reverse (synchromesh)',i('ill26','113 309 571 A'),v={'113 309 571 A':V(None,[C('Fork','adjustable',None,'H 18','2 Feb 54','20-073 227'),C('Fork ends','longer',None,'H 20','14 May 54','20-084 549'),C('Made of','forged steel','sheet metal','H 20','15 June 54','20-088 157')])})
# --- transmission case (ill24) ---
A66=('1 Aug 66','217 000 001'); A65=('6 Apr 65','225 134 863')
E('Transmission case (fully synchronized)',i('ill24','113 301 051 G','113 301 051 H'),v={
 '113 301 051 G':V(None,[C('Room for the clutch','changed to suit the 200 mm clutch',None,'H 202','1 Aug 62','973 736'),C('In front of the main shaft oil seal','an oil return thread',None,'H 208','2 Aug 65','216 000 001')]),
 '113 301 051 H':V(A66,[C('Clutch housing','turned out further',None,'H 211'),C('Bore for the starter shaft','10.98 mm','12.48 mm','H 211')],check='The starter and the flywheel changed at the same time.')})
E('Bush, starting motor shaft',i('ill24','111 301 155','113 301 155'),v={'113 301 155':V(A66,[C('Bore for the starter shaft','10.98 mm','12.48 mm','H 211')],check='The starter and the flywheel changed at the same time.')})
for side,a,b in(('left','113 301 179 A','113 301 179 B'),('left, M 220','113 301 179 D','113 301 179 C'),('right','113 301 180 A','113 301 180 B'),('right, M 220','113 301 180 D','113 301 180 C')):
    ch=[C('Seal','a rubber ring','a paper gasket','H 208')]
    if side.startswith('left'): ch.append(C('Eye on the cover','moved',None,'H 208'))
    E(f'Final drive cover, {side}',i('ill24',a,b),v={b:V(A65,ch)})
E('Seal, final drive cover',i('ill24','113 301 185','113 301 185 A'),v={'113 301 185 A':V(A65,[C('Seal','a rubber ring','a paper gasket','H 208')])})
E('Sealing ring, inner gearshift lever',i('ill24','131 301 225 A'),v={'131 301 225 A':V(('11 Feb 66','216 103 963'),[C('Neck of the gearshift housing','has an extra seal; the neck is changed to suit',None,'H 210')])})
E('Dust cover, inner gearshift lever',i('ill24','211 301 289 A'),v={'211 301 289 A':V(('11 Feb 66','216 103 963'),[C('Length','74 mm','50 mm','H 210'),C('Diameter','50 mm','40 mm','H 210')],check='The parts list gives the same number for both sizes. Measure the old one.')})
# --- fully synchronized gears (ill27) ---
x=lambda *p:[('ill27',a,'*') for a in p]
S65=('7 Sept 65','226 023 528'); J60=('1 June 60','614 456')
E('Gear train, 4th speed',x('113 311 341','211 311 341'),v={'211 311 341':V(J60,[C('Teeth','23 : 28','24 : 27','H 36')])})
E('Gear train, 3rd speed',x('113 311 275 A','211 311 275'),v={'211 311 275':V(J60,[C('Teeth','28 : 23','29 : 22','H 36')]),'113 311 275 A':V(A66,[C('Ratio','changed',None,'H 211')],'VW used this gear until June 1960, and again from August 1966.')})
R=dict(since=None,check='VW’s two books disagree. The parts list starts the 5 mm ring at chassis 867 437 (November 1961), the list of changes at 921 669. Measure the shoulder.',note=None)
CONE=C('Cone for the synchronizer','about 3 mm larger in diameter',None,'H 208')
E('Synchronizer stop ring, 1st speed',x('113 311 247','113 311 247 A','113 311 247 B'),v={'113 311 247 A':dict(R,ch=[C('Shoulder','5 mm wide','3 mm','H 201','27 Mar 62','921 669')]),'113 311 247 B':V(S65,[CONE])})
E('Synchronizer stop ring, 2nd, 3rd and 4th speeds',[('ill27','113 311 295','*'),('ill27','113 311 295 A','*')],v={'113 311 295 A':dict(R,ch=[C('Shoulder','5 mm wide','3 mm','H 201','27 Mar 62','921 669')])})
E('Synchronizer stop ring, 2nd speed',x('113 311 269'),v={'113 311 269':V(S65,[CONE,C('Teeth','every 10th one 2 mm shorter','all the same length','H 213','21 Nov 66','217 061 681')])})
E('Clutch gear, 1st and 2nd speeds',x('113 311 243','113 311 243 A'),v={'113 311 243 A':V(S65,[C('Operating sleeve centred by','six hardened and ground lugs',None,'H 208'),C('1st gear side','0.4 mm shorter, hardened on both sides',None,'H 209')])})
E('Shifting plate, 1st and 2nd gears',[('ill27','113 309 313','1st and 2nd') if False else ('ill27','113 309 313','1st and 2nd gears*'),('ill27','113 311 245','*')],v={'113 311 245':V(S65,[C('Shape','flatter, with a groove on the inside',None,'H 208')])})
E('Gear, 1st speed, on drive pinion',x('113 311 251 A','113 311 251 B'),v={'113 311 251 A':V(None,[C('Gear','13.55 mm wide, without oil groove','11.8 mm, with oil groove','H 204','15 Apr 64','1 285 029')],'The 1-ton buses had the wider gear from 5 August 1963 (chassis 1 144 303).'),'113 311 251 B':V(S65,[CONE])})
E('Gear, 2nd speed, on drive pinion',x('113 311 261','113 311 261 A'),v={'113 311 261 A':V(S65,[CONE])})
E('Selector shaft, 1st and 2nd speed',x('113 311 557','113 311 557 A','113 311 557 B'),v={'113 311 557 A':V(S65,[C('Shaft','longer, with a second bearing between transmission and differential',None,'H 208')]),'113 311 557 B':V(('17 Oct 66','217 044 740'),[C('Shift travel','9 mm','8.5 mm','H 212')])})
SL=('17 Oct 66','217 044 740')
E('Operating sleeve, 1st and 2nd speeds',x('113 311 255 A'),v={'113 311 255 A':V(SL,[C('Outer teeth','43','44','H 212'),C('Width','25 mm','26 mm','H 212')],check='The parts list says it works only with reverse sliding gear 113 311 531 B.')})
E('Reverse sliding gear',x('113 311 531 B'),v={'113 311 531 B':V(SL,[C('Gear','changed to suit the new operating sleeve (43 teeth, was 44)',None,'H 212')],check='The parts list says it works only with operating sleeve 113 311 255 A.')})
E('Concave washer, drive pinion',x('113 311 281'),v={'113 311 281':V(('3 May 60','602 615'),[C('Washer','concave','a flat thrust washer','H 36'),C('Spring force','100–150 kg','80–120 kg','H 212','16 Aug 66','217 017 231')])})
E('Bearing, drive pinion (fully synchronized)',x('113 311 219 A'),v={'113 311 219 A':V(('3 Aug 64','215 000 001'),[C('Type','double tapered roller bearing','ball bearing','H 206')])})
# --- front axle (ill28) ---
E('Torsion spring, front',[('bt16','211 411 021'),('bt16','211 411 023'),('ill28','211 411 021'),('ill28','211 411 023'),('ill28','211 411 033')],v={'211 411 033':V(MAR55,[C('Springs','two with 9 leaves','4 and 5 leaves, or 5 and 5','V 12'),C('Leaves','no longer welded together at the ends',None,'V 206','26 Mar 65','225 128 588')])})
E('Shock absorber, front',[('bt16','211 413 031'),('ill28','211 413 031'),('ill28','111 413 031 G'),('ill28','211 513 031 F')],v={
 '111 413 031 G':V(MAR55,[C('Fichtel & Sachs make','TDZ 26 x 130','26 x 90','V 12'),C('Boge make','T 27 x 130','26 x 90','V 12'),C('Fichtel & Sachs make','S 26 x 130','TDZ 26 x 130','V 13','1 Oct 55','20-146 690'),C('Boge make','TP 27 x 162','T 27 x 130','V 14','30 June 56','188 651')]),
 '211 513 031 F':V(('2 Aug 65','216 000 001'),[C('Use','the same shock absorber front and rear',None,'V 208'),C('Length pressed together','257 mm','260 mm','V 208')],'These are the Fichtel & Sachs ones. Boge followed on 20 August 1965, from chassis 216 014 610.')})
OPT='First only with option M 216 (the 1500 engine), from chassis 1 041 014. On every bus from 5 August 1963.'
for side,n in(('left','211 405 301'),('right','211 405 302')):
    E(f'Steering knuckle, {side}',i('ill28',n,n+' A',n+' C',n+' D'),v={
     n+' A':V(MAR55,[C('Steering levers on the knuckle','lower down, with tie rods of equal length',None,'V 12')]),
     n+' C':V(('17 Sept 62','999 305'),[C('King pin bushes','synthetic material and sintered bronze in layers',None,'V 201')]),
     n+' D':V(('7 Jan 63','1 041 014'),[C('Front wheel bearings','59 mm inner, 45 mm outer',None,'V 202'),C('Torsion arm link pins','thicker',None,'V 203','5 Aug 63','1 144 303'),C('Radius between flange and axle','8 mm','3 mm','V 206','6 Jan 65','215 080 002')],OPT)})
KP=lambda:V(('17 Sept 62','999 305'),[C('King pin bushes','synthetic material and sintered bronze in layers',None,'V 201')])
E('Bush, king pin',i('ill28','211 405 317','211 405 317 B'),v={'211 405 317 B':KP()})
PIN=lambda w:V(AUG63,[C(w,'thicker',None,'V 203')],PL+' It gives the sizes too: 22 mm, was 20 mm.')
E('King pin, lower',i('ill28','211 405 365 A','211 405 365 B','211 405 365 C'),v={'211 405 365 B':KP(),'211 405 365 C':PIN('The link pin that runs in it')})
E('King pin, upper',i('ill28','211 405 367 A','211 405 367 B'),v={'211 405 367 B':KP()})
E('Pin, torsion arm link',i('ill28','211 405 521','211 405 521 A'),v={'211 405 521 A':PIN('Pin')})
for t,a in(('upper',('211 405 105','211 405 105 B','211 405 103 A')),('lower',('211 405 151','211 405 151 A','211 405 153 A'))):
    E(f'Torsion arm, {t}',i('ill28',*a),v={a[2]:V(AUG63,[C('Torsion arm bearings','stronger',None,'V 203'),C('Link pins','thicker',None,'V 203'),C('Open end','sealed with a peened-in plate',None,'V 206','25 Feb 65','225 112 901')],PL)})
WB=lambda *c:V(('7 Jan 63','1 041 014'),list(c),OPT)
FIT=lambda:WB(C('Changed to suit','the new front wheel bearings, 59 mm inner and 45 mm outer',None,'V 202'))
E('Front wheel bearing, inner',i('ill28','211 405 627','211 405 625'),v={'211 405 625':WB(C('Diameter','59 mm',None,'V 202'),C('End play','0.05–0.15 mm',None,'V 202'))})
E('Front wheel bearing, outer',i('ill28','111 405 627','211 405 645'),v={'211 405 645':WB(C('Diameter','45 mm',None,'V 202'),C('End play','0.05–0.15 mm',None,'V 202'))})
E('Oil seal, front wheel bearing',[('bt16','211 401 461'),('ill28','211 405 641 A'),('ill28','211 405 641 B')],v={'211 405 641 B':FIT()})
E('Thrust washer, front wheel',[('bt16','211 401 469'),('ill28','211 405 661'),('ill28','111 405 661')],v={'111 405 661':FIT()})
E('Lock plate, steering knuckle nut',i('ill28','211 405 681','111 405 681'),v={'111 405 681':FIT()})
for s,b,n in(('left','211 401 483','211 405 691'),('right','211 401 484','211 405 692')):
    E(f'Grease cap, front wheel, {s}',[('bt16',b),('ill28',n),('ill28',n+' A')],v={n+' A':FIT()})
for s,n in(('left','211 405 671'),('right','211 405 672')):
    E(f'Nut, steering knuckle, {s}',i('ill28',n,n+' A'),v={n+' A':FIT()})
E('Spacer, front wheel bearing, inner',[('bt16','211 401 459'),('ill28','211 405 631')],v={'211 405 631':V(None,[C('Spacer','has an extra groove, so it comes off more easily',None,'V 6','1 Feb 52','20-021 254')])})
E('Stabilizer',i('ill28','211 411 309'),v={'211 411 309':V(('2 Aug 65','216 000 001'),[C('Stabilizer','18 mm diameter, new on the bus',None,'V 207')])})
E('Stabilizer, ambulance',i('ill28','271 411 309'),v={'271 411 309':V(('2 Aug 65','216 000 001'),[C('Stabilizer','16 mm diameter, new on the ambulance',None,'V 207')])})
# --- steering (ill29) ---
E('Steering gear (LHD)',i('ill29','211 415 049','211 415 049 A'),v={'211 415 049 A':V(None,[C('Oil filler','at the top left',None,'V 13','1 Apr 55','20-122 330'),C('Make','Ate or ZF','ZF only','V 15','6 May 57','250 592'),C('Oil','0.31 litre','0.25 litre','V 209','9 Dec 65','216 073 137'),C('Filling','250 cc of transmission grease','0.31 litre of oil','V 210','29 Aug 66','217 019 115')],'VW doesn’t say why the number changed.')})
E('Steering gear, early (LHD)',i('bt17','211 415 035','211 415 029'),v={'211 415 029':V(('2 Jan 53','20-041 712'),[C('Adjusted','from below',None,'V 8'),C('Steering wheel fixed with','a Woodruff key','splines','V 8'),C('Worm and steering column','one piece',None,'V 8')])})
SPK='The parts list gives the same number for the 3-spoke and the 2-spoke wheel.'
E('Steering wheel, black',[('bt17','211 415 627'),('bt17','211 415 627 a'),('ill29','211 415 651'),('ill29','211 415 655')],v={'211 415 655':V(('2 Jan 53','20-041 712'),[C('Fixed with','a Woodruff key','splines','V 8'),C('Spokes','2','3','V 12','1 Mar 55','20-117 902')],check=SPK)})
E('Steering column tube',[('bt17','211 415 611 a'),('ill29','211 415 555 A')],v={'211 415 555 A':V(None,[C('Wall','2 mm thick','1.5 mm','V 203','4 Oct 63','1 179 545')])})
E('Bracket, steering column tube',[('bt17','415 661'),('bt17','211 415 661'),('ill29','211 415 605 C')],v={'211 415 605 C':V(None,[C('Bracket','with a rubber edge',None,'V 20','13 Dec 60','698 969')])})
E('Locking sleeve, steering ignition lock',i('ill29','211 415 521 B'),v={'211 415 521 B':V(None,[C('Cutout','5 mm longer',None,'V 205','23 Nov 64','235 064 807')])})
E('Tie rod, left',i('ill29','211 415 801','211 415 801 D'),v={'211 415 801 D':V(MAR55,[C('Tie rods','left and right the same length',None,'V 12'),C('Steering levers on the knuckle','lower down',None,'V 12')])})
E('Tie rod, right',i('ill29','211 415 802','211 415 802 D'),v={'211 415 802 D':V(MAR55,[C('Tie rods','left and right the same length',None,'V 12'),C('Steering levers on the knuckle','lower down',None,'V 12')])})
for t,a in(('left-hand thread','811'),('right-hand thread','812')):
    E(f'Tie rod end, {t}',i('ill29','211 415 '+a,'131 415 '+a),v={'131 415 '+a:V(None,[C('Greasing, LHD only','no longer needed','grease nipples','V 21','18 Sept 61','829 682')])})
E('Swing lever shaft',i('ill29','211 415 727 A'),v={'211 415 727 A':V(None,[C('Its bushes','with a grease groove inside; the thrust washer is left out',None,'V 15','28 June 57','267 605'),C('Grease nipples','one, in the middle of the support','two','V 20','16 Dec 60','700 121')])})
E('Steering damper',[('bt17','415 809'),('ill29','211 415 901 F')],v={'211 415 901 F':V(None,[C('Damper','fitted to every bus',None,'V 12','1 Mar 55','20-117 902'),C('Action','lighter',None,'V 22','3 Nov 61','851 390'),C('Fixed to','the swing lever and the lower axle tube','the front frame member','V 22','3 Nov 61','851 390'),C('Boge make, mounting eye','16 mm wide','14 and 18 mm','V 205','28 Aug 64','225 018 938')])})
E('Clamp, steering damper on swing lever',i('ill29','211 415 931','211 415 931 A'),v={'211 415 931 A':V(None,[C('Clamp','no longer used; the damper is fixed to the swing lever itself',None,'V 22','3 Nov 61','851 390')])})
f='/home/claude/oacdp/data/parts/history/changes.yml'; s=open(f).read().split('\n# === rear axle')[0].rstrip()
open(f,'w').write(s+'\n\n# === rear axle, transmission, front axle and steering (read 31 Dec 2026: every H and V page) ===\n'+'\n\n'.join(OUT)+'\n'); print(len(OUT))
