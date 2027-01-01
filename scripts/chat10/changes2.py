# Chat 10, second sitting: "What changed" for the engine, fuel and electrical parts.
# Uses the helpers at the top of ../chat10/changes.py (E, V, C, i).
src=open('/home/claude/save/scripts/chat10/changes.py').read().split('# --- rear axle (ill30) ---')[0]
exec(src)
def link(pg):
    l,n=pg.split(); n=int(n); b='progref4061' if n<200 else 'progref6268'
    k=(n%200+1)//2 + (1 if l=='E' and 22<n<200 else 0)   # page E 22 was scanned twice
    return f'{b}-p/{l.lower()}{k:03d}.html'
M59=('19 May 59','469 447'); J60=('1 June 60','614 456'); JUL62=('30 July 62','970 990'); CL=('30 July 62','971 532'); HEAT=('10 Dec 62','1 040 368')
M216=('7 Jan 63','1 041 014'); A64=('3 Aug 64','215 000 001'); A65=('2 Aug 65','216 000 001'); AUG66=('1 Aug 66','217 000 001'); J53=('2 Jan 53','20-041 712'); D53=('21 Dec 53','20-069 409'); G55=('4 Aug 55','20-137 738')
S64=('29 Sept 64','215 035 574'); R63=('1 July 63','1 139 422'); R64=('30 Jan 64','1 240 982'); SEAL=('18 Apr 66','216 139 032'); J61=('31 July 61','802 986'); HOSE=('8 June 61','792 098'); AL=('11 Apr 60','595 973'); OUT=[]
E15='For the 1500 engine.'; E12='For the 1200 engine.'
# --- crankcase, cylinder heads (ill1) ---
E('Oil pipe with dome',i('ill1','111 101 149','113 101 149 A'),v={
 '111 101 149':V(None,[C('Lower part','12 mm shorter',None,'M 28','18 June 56','181 623'),C('Cap at the end','bell-shaped',None,'M 30','5 Jan 57','224 501')]),
 '113 101 149 A':V(None,[C('Pipe','5 mm longer, so it reaches deeper into the oil',None,'M 37','6 July 59','482 895'),C('Held to the crankcase by','a small bracket',None,'M 214','24 Sept 64','215 033 149')])})
E('Oil pipe with dome (1500 engine)',i('illa1','311 101 149 A'),v={'311 101 149 A':V(None,[C('Held to the crankcase by','a small bracket',None,'M 214','28 Sept 64','225 034 140'),C('End','cut straight','cut at 45°','M 220','5 Jan 66','216 083 301'),C('Pipe','seamless','welded','M 224','24 Nov 66','217 063 548')])})
E('Cylinder head (1200 engine)',i('ill1','111 101 351 A','113 101 351 A','113 101 351 D'),v={
 '111 101 351 A':V(None,[C('Cooling fins','changed',None,'M 20',*D53),C('Spark plug thread','a Heli-Coil insert','a threaded bush','M 36','2 Feb 59','433 401')]),
 '113 101 351 A':V(M59,[C('Cylinder head','changed',None,'M 37'),C('Holes for the push rod tubes','24 mm','23 mm','M 40','2 Mar 60','577 378'),C('Spark plug thread','cut straight into the head','Heli-Coil insert','M 40','7 Apr 60','593 761')]),
 '113 101 351 D':V(None,[C('Holes for the cylinders and rocker shaft','changed for the 34 hp engine',None,'M 41',*J60),C('Seat for the push rod tubes','cone-shaped','rounded','M 46','18 Apr 61','764 224'),C('Intake port','27 mm','25 mm','M 204',*JUL62),C('Sealing area, outside','34 mm','32 mm','M 204',*JUL62)],check='The intake manifold and its sealing ring changed with the port in July 1962. Measure the port before you order.')})
E('Cylinder head (1500 engine)',i('ill1','211 101 351 A','211 101 353'),v={'211 101 353':V(S64,[C('Rocker shaft studs','shorter, with a 9 mm shoulder',None,'M 214'),C('Boss','square','round','M 214')])})
E('Filter, cylinder head breather',[('bt1','101 347'),('ill1','111 101 453')],v={'111 101 453':V(None,[C('Filter','no longer fitted; the head has no bore for it',None,'M 22','1 July 54','20-090 138')],check='The parts list goes on listing it up to engine 3 399 999 (May 1959).')})
RS='The parts list starts it earlier, at engine 5 979 934 (August 1961). VW first fitted it to part of production.'
E('Stud, rocker shaft',[('ill1','113 101 397'),('ill1','113 101 397 A'),('ill1','113 101 397 B'),('illa1','113 101 399 B')],v={
 '113 101 397 A':V(('21 Mar 62','920 086'),[C('Sealing shoulder','12.5 mm diameter','11.5 mm','M 202')],RS),
 '113 101 397 B':V(('12 Mar 64','1 260 275'),[C('Guide shoulder','39 mm long','20 mm','M 210')],'On the 1500 engine from 13 February 1964, chassis 1 249 334.'),
 '113 101 399 B':V(S64,[C('Stud','shorter, with a 9 mm shoulder',None,'M 214')],E15)})
E('Sealing washer, rocker shaft stud',i('ill3','113 109 449','113 109 449 A','113 109 449 B'),v={
 '113 109 449 A':V(('21 Mar 62','920 086'),[C('Washer','larger, for the 12.5 mm shoulder on the stud',None,'M 202')],RS),
 '113 109 449 B':V(S64,[C('The stud it fits','9 mm shoulder',None,'M 214')],E15)})
E('Nut, crankcase stud M 12 × 1.5',i('illa1','113 101 131','113 101 131 A'),v={'113 101 131 A':V(('2 Aug 66','217 003 184'),[C('Nut','self-locking, seals by itself','plain nut with a washer','M 223'),C('Tightening torque','2.5 mkg','3.5 mkg','M 223')],'VW gives these changes for bearing 2 only.')})
E('Sealing washer, crankcase joint',i('illa1','113 101 125'),v={'113 101 125':V(('20 Sept 66','217 030 318'),[C('Seal at the studs of bearing 2','a sealing ring between the crankcase halves','self-locking sealing nuts','M 223')])})
# --- crankshaft (ill2) ---
E('Crankshaft (1200 engine)',[('bt2','105 101'),('ill2','111 105 101'),('ill2','113 105 101 A')],v={'113 105 101 A':V(M59,[C('End thrust taken by','bearing No. 2','bearing No. 1','M 37'),C('End thrust taken by','bearing No. 1 again','bearing No. 2','M 40','29 Jan 60','562 857'),C('Edge of the big end journals','4.5 mm radius','45° bevel','M 48','9 Nov 61','862 099'),C('Oil drillings','on the other side',None,'M 49','5 Dec 61','871 539')])})
E('Crankshaft (1500 engine)',i('ill2','311 105 101 B','311 105 101 F'),v={
 '311 105 101 B':V(None,[C('Journal No. 1','0.005 mm smaller, for more play',None,'M 210','30 Jan 64','1 238 882'),C('Rolled radii','on main journals I and III too','on journal II only','M 219','27 Oct 65','216 050 728')]),
 '311 105 101 F':V(None,[C('Seal at the flywheel','rubber','metal','M 221',*SEAL),C('Oil drilling','double, in an “X”','single','M 225','23 Jan 67','217 088 359')],'The parts list starts F with the rubber seal. The X drilling came nine months later.')})
E('Gear, distributor drive',[('bt2','105 123'),('ill2','111 105 223')],v={'111 105 223':V(None,[C('Made of','bronze (Aeterna VL 22)','steel','M 25','29 Apr 55','20-126 812')])})
E('Pinion, distributor drive',i('ill2','111 105 231','113 105 231','113 105 231 B'),v={'113 105 231 B':V(('25 Jan 61','719 504'),[C('Shaft','with a thrust shoulder',None,'M 45'),C('Its seat in the crankcase','5 mm deeper',None,'M 45'),C('Washers underneath','two, each 0.6 mm','one, 1.25 mm','M 205','29 Aug 62','988 771')])})
E('Pulley, crankshaft (9.5 mm belt)',i('ill2','111 105 251 A','113 105 251 A'),v={'113 105 251 A':V(M59,[C('Ratio to the fan','1 : 1.75','1 : 2','M 37'),C('Timing marks','two, 7.5° and 10°','one, 7.5°','M 43','5 Aug 60','639 531'),C('Hub and disc joined by','arc welding','spot welding','M 206','18 June 63','1 124 435')])})
E('Flywheel',i('ill2','111 105 271','113 105 271 B','211 105 271','211 105 271 C','311 105 271'),v={
 '113 105 271 B':V(None,[C('Joint between plate and hub','stronger',None,'M 47','29 Sept 61','834 347'),C('Gasket at the crankshaft','sheet metal, with a slightly conical face','paper','M 48','31 Oct 61','849 334')]),
 '211 105 271':V(CL,[C('Clutch it takes','200 mm','180 mm','M 204')]),
 '211 105 271 C':V(SEAL,[C('Seal at the crankshaft','rubber','metal','M 221')]),
 '311 105 271':V(AUG66,[C('Teeth','130, on a larger diameter','109','M 222')],check='The starter and the transmission case changed at the same time.')})
E('Gasket, flywheel',i('ill2','111 105 279 A','113 105 279','113 105 279 A'),v={
 '111 105 279 A':V(None,[C('Made of','aluminium foil','paper','M 20','1 Mar 54','20-076 135'),C('Made of','paper, 0.20–0.25 mm','aluminium foil','M 22','25 June 54','20-089 330')]),
 '113 105 279 A':V(('31 Oct 61','849 334'),[C('Made of','sheet metal','paper','M 48')],check='The parts list starts the metal gasket nine months later, at engine 6 908 640 (July 1962).')})
E('Rubber seal, flywheel',i('ill2','311 105 295 A'),v={'311 105 295 A':V(SEAL,[C('Seal','rubber','metal','M 221')])})
for mm,n in(('0.24','281'),('0.30','283'),('0.32','285'),('0.34','287'),('0.36','289')):
    r=[] if n=='289' else ['111 105 '+n]
    E(f'Spacer {mm} mm, flywheel',i('ill2',*r,'113 105 '+n,f'113 105 {n} A'),v={f'113 105 {n} A':V(SEAL,[C('Seal at the flywheel','rubber','metal','M 221')])})
E('Dowel pin, flywheel',i('ill2','111 105 277 A','111 105 277'),v={'111 105 277':V(('16 June 57','262 701'),[C('Length','14 mm','12.5 mm','M 32')])})
E('Gland nut, flywheel',i('ill2','111 105 305','111 105 305 C','111 105 305 E'),v={
 '111 105 305':V(None,[C('Seal','felt, to keep the grease in',None,'M 11','28 Jan 52','20-021 054'),C('Bush','special brass','sintered iron','M 17','28 May 53','20-053 268')]),
 '111 105 305 C':V(G55,[C('Inside','a needle bearing','a bush','M 27')]),
 '111 105 305 E':V(None,[C('Collar','1 mm longer, with less thread',None,'M 48','29 Sept 61','834 347'),C('Nut','about 2 mm longer',None,'M 221','7 May 66','216 149 910')])})
E('Connecting rod (1200 engine)',[('bt2','105 401'),('ill2','111 105 401'),('ill2','113 105 401 A')],v={'113 105 401 A':V(None,[C('Piston pin bearing','1.0 mm off centre',None,'M 207','15 Feb 63','1 070 466')])})
E('Connecting rod (1500 engine)',i('ill2','311 105 401 B'),v={'311 105 401 B':V(None,[C('Weight','515–523 g (grey) or 531–539 g (red)','487–495 g (brown)','M 210','26 Feb 64','1 256 311'),C('Big end cap held by','fitted bolts with nuts','hexagon bolts','M 217',*A65)],check='All four rods must be in the same weight class.')})
OUT[-1]=OUT[-1].rsplit('\n      check:',1)[0]
E('Nut, connecting rod bolt',i('ill2','113 105 427'),v={'113 105 427':V(A65,[C('Big end cap held by','fitted bolts with nuts','hexagon bolts','M 217')],E15)})
E('Bush, piston pin (1200 engine)',i('ill2','111 105 433'),v={'111 105 433':V(None,[C('Play','less; bore 20.00–20.013 mm','20.005–20.020 mm','M 28','23 May 56','180 901'),C('Made from','rolled strip',None,'M 30','4 Oct 56','204 955')])})
E('Bush, piston pin (1500 engine)',i('ill2','311 105 431 A'),v={'311 105 431 A':V(None,[C('Made of','steel and lead bronze','brass','M 220','11 Jan 66','216 087 572')])})
E('Bearing shell, connecting rod',i('ill2','111 105 701 A','113 105 701'),v={'111 105 701 A':V(None,[C('Layers','three','two','M 34','9 Jan 58','318 411')])})
def bearing(t,rows,last):
    b2='No. 2' in t
    more=[C('Oil pocket drilling','5 mm','4 mm','M 216','26 Feb 65','215 112 887'),C('Made of','steel-backed shells with lead','light alloy','M 217','10 June 65','235 166 081')] if b2 else []
    E(t,i('ill2',*rows),v={rows[1]:V(M59,[C('Made of','steel and lead bronze',None,'M 37'),C('Outside diameter','60 mm',None,'M 37')]),last:V(AL,[C('Made of','aluminium, with a thick wall','steel-backed','M 40'),C('Outside diameter','65 mm','60 mm','M 40')]+more)})
for t,n in(('','501'),(' (0.25 mm undersize)','507'),(' (0.50 mm undersize)','513'),(' (0.75 mm undersize)','519')):
    bearing('Main bearing No. 1'+t,[f'111 105 {n} A',f'113 105 {n}',f'113 105 {n} '+('B' if n=='501' else 'A')],f'113 105 {n} '+('B' if n=='501' else 'A'))
for t,n in(('','531'),(' (0.25 mm undersize)','537'),(' (0.50 mm undersize)','543'),(' (0.75 mm undersize)','549')):
    bearing('Main bearing No. 2'+t,[f'111 105 {n} A',f'113 105 {n}',f'131 105 {n}'],f'131 105 {n}')
E('Piston 77 mm, 30 hp engine',i('ill2','111 107 111 C','113 107 111 C'),v={'111 107 111 C':V(None,[C('Top','flat, for a compression of 6.6 : 1',None,'M 23','31 Aug 54','20-095 422')])})
E('Piston 77 mm, 34 hp engine',i('ill2','113 107 111 P','113 107 111 R'),v={'113 107 111 P':V(J60,[C('From the pin to the top','39 mm','38 mm','M 41')])})
for mm,a,b in(('83','311 107 301 A','311 107 301 C'),('83.5','341 107 305','311 107 305 C'),('84','341 107 309','311 107 309 C')):
    E(f'Piston ring, upper, {mm} mm',i('ill6',a,b),v={b:V(A65,[C('Thickness','2 mm','2.5 mm','M 217')])})
for mm,a in(('83','311 107 311'),('83.5','311 107 315'),('84','311 107 319')):
    E(f'Piston ring, lower, {mm} mm',i('ill6',a),v={a:V(A65,[C('Thickness','2 mm','2.5 mm','M 217')])})
# --- valves (ill3) ---
DIS='VW’s two books disagree. The parts list starts this part at engine 7 816 341 (mid 1963), the list of changes in December 1963. Check your cylinder head first.'
ANG=C('Changed to suit','the steeper valves',None,'M 208')
E('Push rod (1200 engine)',[('bt3','109 301'),('bt3','109 301 a'),('ill3','111 109 301 A'),('ill3','113 109 301 C'),('ill3','113 109 301 D')],v={'113 109 301 C':V(M59,[C('Push rod','changed',None,'M 37')]),'113 109 301 D':V(('16 Dec 63','1 219 722'),[ANG],check=DIS)})
E('Push rod (1500 engine)',i('ill3','311 109 301','311 109 301 A'),v={'311 109 301 A':V(R63,[ANG,C('Ball ends','set into the rod','on the outside','M 217',*A65),C('Diameter','9 mm','8.14 mm','M 222','20 June 66','216 173 747'),C('Length','0.8 mm longer',None,'M 222','20 June 66','216 173 747')],check='The parts list gives one number for all of these. Measure the old rod.')})
E('Rocker arm (1200 engine)',[('bt3','109 443'),('ill3','111 109 443'),('ill3','113 109 443 A'),('ill3','113 109 443 B')],v={'113 109 443 B':V(R64,[C('Oil drilling','from the bearing to the adjusting screw',None,'M 210'),C('Outer end of the drilling','welded up','open','M 214','5 Nov 64','215 051 384')])})
E('Rocker arm (1500 engine)',i('ill3','311 109 443','311 109 443 B'),v={'311 109 443 B':V(R63,[ANG,C('Oil drilling','from the bearing to the adjusting screw',None,'M 210','9 Jan 64','1 227 215'),C('Outer end of the drilling','welded up','open','M 214','5 Nov 64','265 055 898')])})
E('Bearing support, rocker shaft',i('ill3','113 109 427','113 109 427 A','113 109 427 C'),v={'113 109 427 A':V(R63,[C('Rocker shaft','in a new position, for steeper valves',None,'M 208')],'On the 1500 engine. The 1200 engine followed on 16 December 1963, chassis 1 219 722.',check='For the 1200 engine the parts list gives an earlier start, engine 7 816 341.'),'113 109 427 C':V(S64,[C('The studs it fits','shorter, with a 9 mm shoulder',None,'M 214')],E15)})
E('Oil deflector ring, valve',i('ill3','113 109 619'),v={'113 109 619':V(R64,[C('Ring','new, on the valve stem',None,'M 210'),C('Valve guides','1 mm shorter',None,'M 210')])})
E('Intake valve',[('bt3','109 601'),('ill3','111 109 601'),('ill3','111 109 601 A'),('ill3','113 109 601 B'),('ill3','311 109 601')],v={'111 109 601 A':V(D53,[C('Head','30 mm','28 mm','M 20'),C('Made of','more heat-resistant steel (CrSi)','CK 45','M 22','1 Oct 54','20-099 252')])})
E('Exhaust valve (1200 engine)',[('bt3','109 611 b'),('ill3','111 109 611 A'),('ill3','113 109 612')],v={'113 109 612':V(None,[C('Stem','stronger where it meets the head',None,'M 38','14 Sept 59','508 847'),C('Made of','two metals',None,'M 47','15 June 61','794 677'),C('Angle of the head','45°','46°','M 207','31 Jan 63','1 061 624')])})
E('Exhaust valve (1500 engine)',i('ill3','311 109 612'),v={'311 109 612':V(M216,[C('Angle of the head','45°','46°','M 207')])})
E('Valve spring (1200 engine)',[('bt3','109 623'),('ill3','111 109 623'),('ill3','113 109 623 A')],v={'113 109 623 A':V(None,[C('Coils','closer together at one end','evenly spaced','M 203','28 May 62','952 458')])})
E('Valve spring (1500 engine)',i('ill3','113 109 623 C'),v={'113 109 623 C':V(None,[C('Length under load','31 mm at 57.2 kg','33.4 mm at 43.8 kg','M 213','3 Aug 64','265 000 335')])})
E('Sealing washer, push rod tube',i('ill3','111 109 345','113 109 345 A'),v={'113 109 345 A':V(None,[C('Made of','white plastic','red or green rubber','M 46','13 June 61','793 372')])})
E('Cam follower',i('ill3','113 109 309 C'),v={'113 109 309 C':V(None,[C('Made','in one piece, with a pressed-in ball socket','in two parts','M 203','14 May 62','944 688'),C('Flange','28.5 mm diameter, 4.9 mm thick','29.5 mm, 3.9 mm','M 215','8 Dec 64','265 069 841')],check='The last change is listed for the 1500 engine only.')})
# --- oil (ill4) ---
E('Oil strainer',i('ill4','111 115 175','111 115 175 A','113 115 175'),v={'111 115 175':V(None,[C('Mesh','16 per cm²','12 per cm²','M 29','7 Aug 56','193 306')]),'111 115 175 A':V(('5 Jan 57','224 501'),[C('Strainer','with a water trap',None,'M 30'),C('Oil pipe above it','ends in a bell-shaped cap',None,'M 30')])})
E('Cover, oil strainer',i('ill4','111 115 181 B','113 115 181 A'),v={'113 115 181 A':V(None,[C('Held by','cap nuts and copper washers','hexagon nuts and spring washers','M 211','20 Mar 64','1 271 732'),C('Thread for the drain plug','drawn from the plate itself, with a shoulder','a plate welded in','M 219','11 Jan 66','216 085 115')])})
E('Oil filler and breather',[('bt4','115 471 b'),('ill4','111 115 451'),('ill4','111 115 451 C'),('ill4','211 115 451 A'),('ill4','211 115 451')],v={
 '111 115 451 C':V(G55,[C('Breather','with a cover plate',None,'M 27')],'The parts list starts it a little later, at engine 1 120 615.'),
 '211 115 451':V(HOSE,[C('Crankcase fumes','go through a hose to the air cleaner','left through a breather tube','M 46'),C('Drain passage','6 mm','3 mm','M 202','18 Apr 62','934 616')])})
E('Oil filler and breather (1500 engine)',i('ill4','113 115 451 B'),v={'113 115 451 B':V(None,[C('Passage in the filler neck','larger',None,'M 218',*A65)])})
E('Gland nut, oil filler',i('ill4','113 115 495'),v={'113 115 495':V(None,[C('Collar','5 mm high','3.8 mm','M 48','20 Nov 61','866 077')])})
E('Plunger, oil pressure relief valve (1500 engine)',i('ill4','311 115 411'),v={'311 115 411':V(None,[C('Plunger','with a groove all round','without','M 223','15 Aug 66','217 010 233')])})
E('Oil cooler',[('bt4','117 021'),('ill4','111 117 021 D')],v={'111 117 021 D':V(None,[C('Made','brazed and painted black, without a support','soldered, with a support','M 31','10 Apr 57','249 436'),C('Height','226.5 mm, 32 tubes','254 mm, 36 tubes','M 31','10 Apr 57','249 436'),C('Plate','perforated',None,'M 204',*JUL62)])})
# --- cooling (ill5) ---
E('Fan',[('bt5','119 031'),('ill5','113 119 031'),('ill5','113 119 031 A'),('illb5','131 119 031')],v={
 '119 031':V(None,[C('Blades','1.5 mm thick','1.25 mm','M 19','14 Oct 53','20-063 686')]),
 '113 119 031':V(None,[C('Hole for the shaft','28 mm, for the 180 watt generator','20 mm','M 38','2 Oct 59','519 827'),C('Blades','28','16','M 44','8 Nov 60','679 977'),C('Hole for the shaft','20 mm','28 mm','M 44','8 Nov 60','679 977')]),
 '113 119 031 A':V(JUL62,[C('Shape','changed, to move more air',None,'M 204')])})
E('Housing, fan',[('ill5','113 119 025 C'),('illa5','113 119 025 B'),('illb5','113 119 025 E')],v={
 '113 119 025 B':V(HEAT,[C('Warm air for the bus','fresh air, warmed in heat exchangers','air that had cooled the cylinders','M 206')]),
 '113 119 025 E':V(('3 Aug 64','215 004 262'),[C('Cooling air controlled by','4 flaps inside the housing','a throttle ring in front of the fan','M 213')])})
FL=lambda:V(('3 Aug 64','215 004 262'),[C('Cooling air controlled by','4 flaps inside the fan housing','a throttle ring in front of the fan','M 213')],'New with this change.')
for t,n in(('Cooling air regulator, left','113 119 209'),('Cooling air regulator, right','113 119 210'),('Connecting rod, cooling air regulator','113 119 289'),('Return spring, connecting rod','113 119 279')): E(t,i('illb5',n),v={n:FL()})
E('Thermostat',[('bt5','119 159'),('ill5','111 119 159'),('ill5','111 119 159 A')],v={'111 119 159 A':V(('28 Sept 61','834 154'),[C('Opens at','65–70 °C','75–80 °C','M 47')])})
E('Cover plate, engine, front',[('bt5','119 513'),('ill5','111 119 517'),('ill5','113 119 517 B'),('illb5','211 119 517 B')],v={'113 119 517 B':V(None,[C('Hole and grommet for the pre-heating pipe','added','none','M 42',*J60)])})
E('Cover plate, engine, rear',i('ill5','211 119 527','113 119 527 C'),v={'113 119 527 C':V(('9 Oct 59','520 045'),[C('Plate','wider from front to back',None,'M 39'),C('Rear cross panel of the body','narrower, with a changed seal',None,'M 39')])})
# --- fuel pump and lines (ill6) ---
E('Fuel pump',[('bt6','127 025 a'),('ill6','111 127 025 B'),('ill6','211 127 025')],v={
 '111 127 025 B':V(None,[C('Filter','plastic','none','K 9','8 Dec 58','417 115')]),
 '211 127 025':V(M59,[C('Pump','new design',None,'K 10'),C('Outlet pipe','points upwards',None,'K 13','16 Jan 61','716 433'),C('Rocker arm','pressed steel, with a longer spring','two castings','K 201','15 Jan 62','889 645'),C('Inlet valve','a leaf spring flap','a plastic disc','K 203','1 June 63','1 125 406')])})
E('Rocker arm, fuel pump (one piece)',i('ill6','113 127 117 A'),v={'113 127 117 A':V(('15 Jan 62','889 645'),[C('Made','as one pressed part','from two castings','K 201'),C('Its spring','longer',None,'K 201')])})
E('Collar, fuel pump diaphragm',i('ill6','113 127 149 A'),v={'113 127 149 A':V(('1 Apr 66','216 130 952'),[C('Collar','plastic, in two pieces','rubber','K 209')])})
E('Flange under the fuel pump',[('bt6','127 301'),('ill6','111 127 303'),('ill6','113 127 303')],v={
 '111 127 303':V(None,[C('Oil hole at the top','left out','4 mm','K 5','19 Aug 54','20-093 891')]),
 '113 127 303':V(None,[C('Holes for the studs','9.2 mm','8.4 mm','K 202','13 Aug 62','980 084'),C('Material','new, red-brown','dark brown','K 203','8 Aug 63','1 141 835'),C('Two oil return holes','left out',None,'K 209','4 Mar 66','216 116 153')])})
E('Push rod, fuel pump',i('ill6','111 127 307','113 127 307'),v={'111 127 307':V(None,[C('Ends','both ground round',None,'K 6','12 Feb 55','20-116 095')]),'113 127 307':V(None,[C('Diameter','7.83 mm','7.9 mm','M 202','19 Mar 62','918 413')])})
SM=C('Fuel line','thinner: 17 mm² inside','32 mm²','K 4')
E('Fuel line to the carburetor',i('ill6','111 127 511','111 127 511 A'),v={'111 127 511 A':V(J53,[SM],'The parts list gives 6 mm outside, was 8 mm.')})
E('Fuel line to the pump',i('ill6','211 127 521','111 127 521 A','113 127 521 A'),v={'111 127 521 A':V(J53,[SM],'The parts list gives 6 mm outside, was 8 mm.')})
E('Nipple, fuel line',i('ill6','111 127 531','111 127 531 A'),v={'111 127 531 A':V(J53,[C('The line it fits','thinner','8 mm','K 4'),C('Angle','40°','60°','K 4','13 Feb 53','20-045 180'),C('Angle','33°','40°','K 5','11 Aug 53','20-058 075')])})
E('Union nut, fuel line',i('ill6','111 127 541','111 127 541 A'),v={'111 127 541 A':V(J53,[C('The line it fits','thinner','8 mm','K 4')])})
E('Clip, fuel hose',i('ill6','111 127 537 A'),v={'111 127 537 A':V(None,[C('Fuel hose','held by clips at the pump and the carburetor',None,'K 210','22 Oct 66','217 045 893'),C('Clip','one tightening lug','two','K 211','27 June 67','217 143 801')])})
# --- carburetor, manifold, air cleaner (ill7) ---
E('Carburetor, by type',[('ill7',x) for x in('26 VFIS','28 PCI','28 PICT','28 PICT-1','30 PICT-1')],v={
 '28 PCI':V(J53,[C('Type','28 PCI','26 VFIS','K 4'),C('Ball valves','bronze','steel','K 5','18 June 53','20-054 994'),C('Main and air correction jets','117.5 and 195','122.5 and 200','K 6','31 Aug 54','20-095 422'),C('Float','nylon, 5.7 g',None,'K 6','15 Feb 55','20-117 922'),C('Air correction jet','180','195','K 6',*MAR55),C('Venturi','plastic','light metal','K 9','23 May 58','361 100')]),
 '28 PICT':V(None,[C('Ring that holds the choke cover','stronger lugs',None,'K 13','9 Dec 60','695 548'),C('Idle cut-off valve','electromagnetic, with a g 45 jet (1500 engine)',None,'K 202',*M216)],'With an automatic choke. The parts list starts it with the 34 hp engine, engine 5 000 001 (June 1960).'),
 '28 PICT-1':V(('7 Nov 63','1 197 688'),[C('Choke works with','a diaphragm under a metal cap','a piston','K 204'),C('Fast idle cam','6 steps','9 steps','K 204')],'The 1500 engine followed on 11 November 1963, chassis 1 200 943.'),
 '30 PICT-1':V(A65,[C('Type','30 PICT-1',None,'K 208'),C('Linkage pulled back by','a return spring','a pressure spring','K 209','29 Dec 65','216 082 564'),C('Throttle shaft','thicker, with two shims','without shims','K 211','1 June 67','217 133 143')])})
for t,n in(('Return spring, accelerator cable','113 129 881'),('Bracket, return spring','113 129 885')): E(t,i('illa7',n),v={n:V(('29 Dec 65','216 082 564'),[C('Linkage pulled back by','a return spring','a pressure spring','K 209')],'New with this change.')})
E('Manifold, intake and pre-heating pipe (1200 engine)',i('ill7','111 129 701 E','113 129 701 D'),v={'113 129 701 D':V(None,[C('Pre-heating pipe','20 × 2.5 mm','20 × 2.0 mm','M 48','12 Oct 61','838 698'),C('Carburetor flange','7 mm thick','5.5 mm','M 201','2 Apr 62','925 356'),C('Pipe at the cylinder head','27 mm','25 mm','M 204',*JUL62)],check='The cylinder head port changed at the same time in July 1962.')})
E('Air cleaner (suspended)',[('illa7','261 129 611 D'),('ill7','261 129 613 D')],v={'261 129 613 D':V(HOSE,[C('Crankcase breather','joined to the air cleaner by a hose','its own tube','M 46'),C('The hose goes to','the oil reservoir','the air intake','M 201','20 Feb 62','905 991')])})
E('Connecting tube, oil breather',i('illa7','211 129 653 A'),v={'211 129 653 A':V(HOSE,[C('Crankcase breather','joined to the air cleaner by this tube','its own tube','M 46'),C('Length','935 mm','905 mm','M 48','4 Dec 61','871 337')])})
E('Elbow, air cleaner',i('illa7','211 129 655 C'),v={'211 129 655 C':V(('6 Nov 63','1 197 411'),[C('Air cleaner','on the right, on the end plate of the engine compartment','on the left, on the fan housing','K 204')],'The parts list starts this elbow a little later, at chassis 1 199 841.')})
# --- clutch (ill8) ---
CLC=lambda *c:V(CL,[C('Diameter','200 mm','180 mm','M 204')]+list(c))
E('Clutch cover and pressure plate',[('bt9','211 141 025'),('ill8','211 141 025 D'),('ill8','211 141 025 B')],v={'211 141 025 B':CLC(C('Pressure','380–420 kg','390–420 kg','M 204'),C('Springs','heat-resistant',None,'M 204'),C('Springs','one diaphragm spring','coil springs','M 222','1 June 66','216 162 084'))})
E('Clutch plate (with torsion springs)',i('ill8','111 141 031 F','311 141 031 D'),v={'311 141 031 D':CLC(C('Hub','30 mm long','34 mm','M 220','9 May 66','216 151 556'),C('Lining springs','double','single','M 222','1 June 66','216 162 084'))})
E('Clutch release bearing',[('bt9','141 165'),('ill8','111 141 167 C')],v={'111 141 167 C':V(None,[C('Type','ball bearing','carbon ring','M 32','21 May 57','257 373'),C('Ring','plastic','graphite','M 212','2 Sept 64','285 020 602'),C('Ring treated with','molybdenum disulphide',None,'M 219','15 Dec 65','216 075 759')])})
A65L=('6 Apr 65','225 134 863')
E('Clutch operating lever',i('ill8','111 141 719 B','131 141 719'),v={'111 141 719 B':V(None,[C('Fixed to the shaft by','splines and a circlip','a clamp screw','M 47','2 Oct 61','835 705')]),'131 141 719':V(A65L,[C('Lever','straight','bent','M 216'),C('Cable adjusted with','a wing nut','a hexagon nut','M 216')])})
E('Wing nut, clutch cable',i('ill37','131 721 349'),v={'131 721 349':V(A65L,[C('Cable adjusted with','a wing nut','a hexagon nut','M 216')],'The parts list starts it at chassis 215 134 683.')})
# --- fuel tank (ill21) ---
E('Filler cap, fuel tank',[('bt10','201 551 b'),('bt10','201 551 c'),('ill21','111 201 551'),('ill21','111 201 551 A'),('bt10','211 201 551'),('ill21','211 201 551')],v={'111 201 551 A':V(('4 Aug 52','20-030 868'),[C('Filler neck','smaller','100 mm','K 3')],check='VW’s two books disagree: the list of changes gives the new neck as 60 mm, the parts list this cap as 80 mm. Measure the neck.')})
E('Fuel tap',i('ill21','211 209 021 A','211 209 021 E'),v={'211 209 021 E':V(MAR55,[C('Worked by','a cable from the cab',None,'K 6'),C('Seal','cork','Thiokol','K 6'),C('Tap','changed, with a rubber cap',None,'K 10','23 Feb 60','573 258'),C('Seal','Thiokol','cork, or both together','K 13','10 Mar 61','746 036'),C('Tap','no longer fitted; the bus has an electric fuel gauge',None,'K 14',*J61)])})
for t,n in(('Feed pipe, fuel tank','311 201 221'),('Nut, feed pipe','311 201 231 A'),('Gasket, feed pipe','311 201 235')): E(t,i('ill21',n),v={n:V(J61,[C('On the tank','this pipe, and an electric fuel gauge','a fuel tap with a reserve','K 14')],'New with this change.')})
OUT[-3:]=[o.replace('a fuel tap with a reserve','a fuel tap') for o in OUT[-3:]]
E('Gasket, fuel gauge tank unit',i('ill53','113 919 133'),v={'113 919 133':V(None,[C('Made of','rubber','cork','K 207','9 Nov 64','215 062 966')])})
# --- exhaust and heating (ill22) ---
DP=('17 Sept 63','1 167 863'); W60=('27 May 64','1 306 308')
E('Muffler (1200 engine)',i('ill22','211 251 051 B','211 251 053 C','211 251 053 J'),v={
 '211 251 051 B':V(None,[C('Muffler','one chamber, two tail pipes and a pipe for pre-heating',None,'M 26',*G55),C('Top','zinc paint','black paint','M 36','18 Mar 59','449 484')]),
 '211 251 053 C':V(M59,[C('Joints','conical asbestos seals, held by clips',None,'M 37')]),
 '211 251 053 J':V(HEAT,[C('Connects to','heat exchangers','heater junction boxes','M 206'),C('Damper pipe held by','a bracket and clip on the muffler','the bumper bracket','M 209',*DP)])})
E('Seal between heat exchanger and muffler',i('ill22','111 251 233 B'),v={'111 251 233 B':V(None,[C('Inside diameter','35.1 mm','35.5 mm','M 207','15 Mar 63','1 080 848')])})
for t,n in(('Bracket, damper pipe','211 251 301'),('Clip, damper pipe bracket','211 251 307')): E(t,i('ill22',n),v={n:V(DP,[C('Damper pipe held by','this bracket and clip, on the muffler','the bumper bracket','M 209')],'New with this change.')})
LUG=C('Halves held together by','metal lugs','screws','M 47','1 Aug 61','803 985')
E('Heater junction box, left',i('ill22','111 255 101 C','113 255 101 A'),v={'113 255 101 A':V(None,[C('Connection for the pre-heating pipe','added',None,'M 41',*J60),LUG])})
E('Heater junction box, right',i('ill22','111 255 102 C','113 255 102'),v={'113 255 102':V(None,[LUG])})
HX=lambda *c:V(HEAT,[C('Warm air for the bus','fresh air, warmed in this heat exchanger','air that had cooled the cylinders','M 206'),C('Warm air outlet','60 mm','50 mm','M 212',*W60),C('Inside','with ribs',None,'M 214','1 Sept 64','215 019 890')]+list(c)+[C('Hole for the flap shaft','7.5 mm','6.5 mm','M 218','26 Aug 65','216 017 639')])
E('Heat exchanger, left',i('ill22','113 255 107'),v={'113 255 107':HX()})
OUT[-1]=OUT[-1]+"\n        - {what: \"Heating tube\", now: \"seamless\", was: \"welded from two pieces\", date: \"3 January 1966\", chassis: \"216 083 208\", page: \"M 220\", link: progref6268-p/m010.html}"
E('Heat exchanger, right',i('ill22','113 255 108'),v={'113 255 108':HX(C('Heating tube','one piece','welded from two pieces','M 216','5 Apr 65','215 133 783'))})
for s,n in(('left','147'),('right','148')): E(f'Heater flap lever, {s}',i('ill22',f'113 255 {n} A',f'113 255 {n} B'),v={f'113 255 {n} B':V(W60,[C('Warm air outlet','60 mm','50 mm','M 212')])})
E('Heater pipe, rear',i('ill22','211 255 715 A','211 255 715 B'),v={'211 255 715 B':V(W60,[C('Warm air outlet','60 mm','50 mm','M 212')])})
E('Fixing parts, heater cable',i('ill22','111 298 101','111 298 101 A'),v={'111 298 101 A':V(('4 Nov 65','226 054 822'),[C('Fixing of the cable to the heat exchanger','changed',None,'M 219')])})
for s,n in(('left','291'),('right','292')): E(f'Hose, fan housing to heat exchanger, {s}',i('ill22',f'113 255 {n} A'),v={f'113 255 {n} A':V(HEAT,[C('Warm air for the bus','fresh air, warmed in heat exchangers','air that had cooled the cylinders','M 206')],'New with this change.')})
E('Pre-heating pipe (1500 engine)',i('ill22','211 255 359 A','113 255 355 F'),v={'113 255 355 F':V(('2 May 66','216 147 398'),[C('Warm air for the carburetor','from the heat exchanger','from under the cylinder head','M 221')])})
E('Air deflector plate, rear right (1500 engine)',i('illb5','211 119 358 A','131 119 358'),v={'131 119 358':V(('2 May 66','216 147 398'),[C('Warm air for the carburetor','from the heat exchanger','from under the cylinder head','M 221')])})
# --- generator, belt (ill49) ---
E('Generator (Bosch)',i('ill49','111 903 021 H','211 903 021 B','131 903 021','211 903 031 A'),v={
 '111 903 021 H':V(None,[C('Output','180 watts','160 watts','E 21','25 June 59','483 965')]),
 '211 903 021 B':V(M216,[C('Output','200 watts',None,'E 203')],'First with the 1500 engine.'),
 '131 903 021':V(A65,[C('Housing','105 mm diameter, blown through with air','90 mm, air sucked through','E 209'),C('Connections','push-on','screwed','E 209')],check='VW gives two dates. Page E 212 says the bus got its 105 mm generator a year later, on 1 August 1966. Measure yours.'),
 '211 903 031 A':V(AUG66,[C('Voltage','12 volts','6 volts','E 212')])})
E('Voltage regulator',i('ill49','113 903 801 F','311 903 801','131 903 801'),v={'311 903 801':V(M216,[C('Mounted','on the right wheel housing','on the generator','E 203')],'First with the 1500 engine.'),'131 903 801':V(A65,[C('Regulator','changed, with the new generator',None,'E 209')])})
NB2=C('Belt','narrower','13 mm wide','E 9')
E('Belt, generator',[('bt36','903 137 a'),('ill49','111 903 137'),('ill49','111 903 137 B')],v={'111 903 137 B':V(D53,[C('Width','narrower, with synthetic fibre inside','rubber and cord','E 9'),C('Type','tropical belt as standard',None,'M 37','16 July 59','490 808')],'The parts list gives 9.5 mm, was 13 mm.')})
E('Pulley, generator',[('bt36','903 109'),('ill49','111 903 109'),('ill49','111 903 109 A')],v={'111 903 109 A':V(D53,[NB2])})
E('Pulley with hub, generator',i('ill49','111 903 109 B','113 903 109'),v={'111 903 109 B':V(G55,[C('Driven by','lugs of two different widths',None,'M 27'),C('Nut','21 mm','36 mm','M 27')]),'113 903 109':V(None,[C('Rear disc','2.5 mm thick','2 mm','M 42','23 June 60','624 263'),C('Ratio','1.75 : 1','1.8 : 1','M 45','27 Jan 61','721 758')])})
E('Nut, generator pulley',[('bt36','119 141'),('ill49','111 119 141'),('ill49','111 903 181')],v={'111 903 181':V(G55,[C('Nut','21 mm hexagon','36 mm','M 27')],'The parts list starts it a little later, at engine 1 120 615.')})
# --- ignition (ill50, ill51), starter (ill52) ---
E('Distributor (Bosch)',i('ill51','311 905 205','111 905 205 N','131 905 205'),v={
 '311 905 205':V(J60,[C('Timing advanced by','vacuum only','centrifugal weights','E 25')]),
 '111 905 205 N':V(('3 Feb 64','1 242 824'),[C('Type','ZV/JU 4 R 3, smaller','ZV/PAN, larger','E 205'),C('Cam for cylinder 3','2° later',None,'E 207','3 Aug 64','215 000 001')],'VW gives chassis 1 240 013 for the 1500 engine.'),
 '131 905 205':V(A65,[C('Timing','7.5° before top dead centre',None,'E 209')],'One of the few changes where VW prints the part number itself.')})
LOCK='One key fits all the locks.'
E('Ignition and starter lock',[('ill50','111 905 801'),('ill50','211 905 811 C'),('ill51','211 905 811 C'),('ill51','211 905 803')],v={
 '211 905 811 C':V(MAR55,[C('Ignition and starter','on one key','separate','E 11'),C('Starter','can’t be worked again while the engine runs',None,'E 25',*J60)]),
 '211 905 803':V(AUG66,[C('Lock cylinder','can be taken out; one key for the whole bus','a separate ignition key','E 212')])})
E('Holder, ignition cables',[('ill50','311 905 451'),('ill51','311 905 451')],v={'311 905 451':V(('4 May 59','468 258'),[C('Cables held by','three rubber holders on the fan housing','a tube','E 21')])})
E('Starter motor (Bosch)',i('ill52','311 911 021','211 911 023'),v={'311 911 021':V(M216,[C('Output','0.6 hp',None,'E 203')],'First with the 1500 engine.'),'211 911 023':V(AUG66,[C('Voltage','12 volts','6 volts','E 212'),C('Pinion','smaller',None,'E 211')],check='The flywheel and the transmission case changed at the same time.')})
E('Strap, battery',[('ill52','211 915 305','*'),('ill52','211 915 305 B','*')],v={'211 915 305 B':V(MAR55,[C('Battery held by','a lever lock','a clamp and spring','E 11'),C('Battery','77 Ah','84 Ah','E 11')])})
# --- instruments, headlamps (ill53) ---
E('Fuse box',i('ill53','111 937 031','211 937 035','211 937 037'),v={'211 937 035':V(('10 Feb 60','569 929'),[C('Fuses','8, with two for the low beam','6','E 24')]),'211 937 037':V(J60,[C('Box','transparent, under the parcel shelf',None,'E 26')])})
BEAM=C('Low beam','asymmetric, reaching further on the kerb side','the same on both sides','E 25')
BEAM=C('Low beam','asymmetric','symmetric','E 25')
for s,b,n,m in(('left','211 941 021','211 941 021','211 941 039'),('right','211 941 022','211 941 022','211 941 040')):
    E(f'Headlamp, {s} (Hella)',[('bt37',b),('ill53',n+' A'),('ill53',m)],v={m:V(J60,[BEAM])})
    E(f'Headlamp, {s} (Bosch)',i('ill53',n+' D',m+' A'),v={m+' A':V(J60,[BEAM])})
E('Lens, headlamp (Hella)',i('ill53','211 941 115','211 941 115 E'),v={'211 941 115 E':V(J60,[BEAM])})
E('Lens, headlamp (Bosch)',i('ill53','211 941 115 D','211 941 115 F'),v={'211 941 115 F':V(J60,[BEAM])})
E('Adjusting hook, headlamp',i('ill53','111 941 137','111 941 137 A'),v={'111 941 137 A':V(J60,[BEAM])})
SB=lambda:V(('3 Dec 63','1 211 643'),[C('Headlamp adjustment','changed, to meet rules in export countries',None,'E 205')])
E('Retainer, sealed beam unit',i('ill53','111 941 153 C','111 941 153 D'),v={'111 941 153 D':SB()})
E('Retainer spring, headlamp lens',[('ill53','111 941 125 B','111 941 115 B'),('ill53','111 941 125 C')],v={'111 941 125 C':SB()})
E('Guide, flat connector (headlamp)',i('ill53','131 941 341'),v={'131 941 341':V(A65,[C('Cables joined by','flat push-on connectors in a guide','press-button connectors','E 209')],'New with this change.')})
E('Relay, headlamp flasher (6 volt)',i('ill53','311 941 581 C'),v={'311 941 581 C':V(A65,[C('High and low beam changed by','the lever at the steering wheel','a foot switch','E 210'),C('Earth','a flat connector',None,'E 210')],'New with this change.')})
OUT[-1]='\n'.join(l for l in OUT[-1].split('\n') if 'Earth' not in l)
E('Oil pressure switch',[('bt37','935 101 a'),('ill53','113 919 081')],v={'113 919 081':V(None,[C('Switch','can’t be adjusted','adjustable','E 26',*J60),C('Works at','0.15–0.45 atü','0.3–0.6 atü','E 29','29 May 61','782 623')])})
E('Switch, reversing light (ambulance)',i('ill53','271 941 521 A'),v={'271 941 521 A':V(('27 Sept 62','1 002 040'),[C('Worked by','the speedometer cable','the gearshift rod','E 202')])})
# --- lights (ill54), indicators (ill55) ---
LP=('30 Apr 58','351 736'); LPN='On every bus from 19 May 1958, chassis 357 388.'
E('Lens, licence plate light',[('ill54','211 945 315'),('ill54','211 945 315 A','*'),('ill54','211 943 121 C')],v={'211 945 315 A':V(J53,[C('Glass','on the inside','on the outside','E 6')]),'211 943 121 C':V(LP,[C('Light on the plate','better',None,'E 20'),C('Recess for the plate and rear lid','changed',None,'E 20')],LPN)})
E('Bulb holder, licence plate light',i('ill54','211 943 161 A','211 943 161 C'),v={'211 943 161 C':V(LP,[C('Light on the plate','better',None,'E 20')],LPN)})
TWO=lambda:V(J61,[C('Rear light','two compartments',None,'E 30')])
for t,a,b in(('Lens, rear light','211 945 241 A','211 945 241 D'),('Reflector, rear light','211 945 237 B','211 945 237 F'),('Seal, rear light','211 945 245','211 945 245 B')): E(t,i('ill54',a,b),v={b:TWO()})
E('Direction indicator switch',[('ill55','211 953 513 B','from Chassis No. 614 456*'),('ill55','211 953 513 C'),('ill55','211 953 513 D')],v={'211 953 513 B':V(J60,[C('Indicators','flashing lights on every bus','arms','E 25')]),'211 953 513 D':V(A65,[C('The lever also changes','high and low beam','a foot switch did','E 210')])})
OUT[-1]=OUT[-1].replace('was: "a foot switch did"','was: "only the indicators"')
TI=lambda:V(AUG63,[C('Front indicator','larger, with yellow glass',None,'E 204')],'The parts list puts this change at chassis 1 144 282, 21 numbers earlier.')
for s,n in(('left','1'),('right','2')):
    E(f'Lens, front indicator, {s} (yellow)',i('ill55',f'211 953 16{n} B'),v={f'211 953 16{n} B':TI()})
    E(f'Bulb holder, front indicator, {s}',i('ill55',f'211 953 05{n} E'),v={f'211 953 05{n} E':TI()})
EM=lambda:V(A65,[C('Emergency light','a red switch turns on all the indicators at once',None,'E 210')],'For certain export countries.')
E('Relay, emergency light',i('ill55','111 953 225','211 953 227'),v={'111 953 225':EM()})
E('Switch, emergency light',i('ill55','111 953 235','111 953 235 A'),v={'111 953 235':EM()})
E('Relay, direction indicators',i('ill55','111 953 185 C','211 953 183 A'),v={'111 953 185 C':V(None,[C('Earth','by a flat connector',None,'E 210',*A65)]),'211 953 183 A':V(None,[C('Voltage','12 volts','6 volts','E 212',*AUG66),C('Housing','smaller',None,'E 215','3 May 67','217 121 262')])})
# --- wipers, speedometer (ill56) ---
E('Motor, windshield wiper',[('ill56','211 955 111'),('ill56','211 955 111 K'),('ill56','211 955 111 N'),('ill56','211 955 111 Q'),('illa56','211 955 113 G')],v={
 '211 955 111 K':V(MAR55,[C('Motor','stronger',None,'E 11'),C('Motor','stronger again',None,'E 24','4 Mar 60','579 519')]),
 '211 955 111 N':V(A64,[C('Wipers','park by themselves',None,'E 207'),C('Motor mounted on','a frame that also carries the wiper shafts',None,'E 207')]),
 '211 955 111 Q':V(A65,[C('Speeds','two','one','E 210')]),
 '211 955 113 G':V(AUG66,[C('Voltage','12 volts','6 volts','E 212')])})
E('Frame, windshield wiper',[('ill56','211 955 605'),('illa56','211 955 605 A')],v={'211 955 605':V(A64,[C('Motor and wiper shafts','on one frame',None,'E 207')],'New with this change.')})
E('Windshield wiper shaft with crank',[('ill56','211 955 215'),('ill56','211 955 215 C'),('ill56','211 955 221 A'),('illa56','211 955 221 B')],v={'211 955 221 A':V(A64,[C('Shafts mounted on','the wiper frame',None,'E 207')])})
E('Switch, windshield wiper',[('ill56','211 955 511 B'),('ill56','211 955 511 C'),('illa56','211 955 517')],v={'211 955 517':V(A65,[C('Switch','turns, with three positions','push-pull','E 210')],'The parts list still calls it a push-pull switch.')})
WA='4 Mar 60','579 519'
E('Wiper arm',i('ill56','211 955 421 B','211 955 407'),v={'211 955 407':V(WA,[C('Blade','comes off the arm',None,'E 24'),C('Pressure on the glass','higher',None,'E 24')])})
E('Wiper blade (aluminium colored)',i('ill56','221 955 425 C'),v={'221 955 425 C':V(WA,[C('Blade','comes off the arm',None,'E 24')],'Until then arm and blade had one part number.')})
E('Screw cap with pump, windshield washer',i('ill56','211 955 977'),v={'211 955 977':V(A64,[C('Washer','a container with a hand pump',None,'E 207')],'VW lists this for the 1-ton buses only.')})
E('Speedometer (km)',[('bt39','241 957 021'),('bt39','211 957 021'),('ill56','211 957 021'),('ill56','211 957 021 D')],v={
 '211 957 021':V(D53,[C('Scale','to 100 km/h','to 80 km/h','E 9')]),
 '211 957 021 D':V(MAR55,[C('Speedometer','larger, with the warning lights in view',None,'E 11'),C('Light','can be dimmed',None,'E 11'),C('Scale','to 120 km/h, without red marks','to 100 km/h, with red marks','E 25',*J60),C('Indicator light','green','red','E 30','31 July 61','803 456')],check='The parts list gives one number for the 100 and the 120 km/h scale.')})
E('Speedometer (miles)',i('ill56','241 957 023','211 957 023 C'),v={'211 957 023 C':V(MAR55,[C('Speedometer','larger, with the warning lights in view',None,'E 11'),C('Light','can be dimmed',None,'E 11'),C('Gear change marks','added',None,'E 202','25 Oct 62','1 017 934')],check='VW lists the gear change marks for two models, 241 and 265.')})
MET=C('Casing','metal, in a plastic cover','a plastic tube','E 201','23 Jan 62','891 205')
E('Cable, speedometer (LHD)',i('ill56','211 957 801','211 957 801 D'),v={'211 957 801':V(None,[C('Cover','Mipolam (plastic)',None,'E 7',*J53)]),'211 957 801 D':V(None,[MET])})
E('Cable, speedometer (RHD)',i('ill56','211 957 801 F','214 957 801 D'),v={'214 957 801 D':V(None,[MET])})
# --- wiring (ill57) ---
E('Main harness, early',i('ill57','211 971 011','241 971 011','211 971 011 E'),v={'241 971 011':V(None,[C('Harness','runs in the right side member','in the roof frame','E 3','11 Feb 52','20-021 555'),C('Cable for the roof lamp','no longer part of it',None,'E 3','11 Feb 52','20-021 555')],'The harness first made this way came right after 211 971 011. The August 1963 list leaves its number out.')})
f='/home/claude/oacdp/data/parts/history/changes.yml'; M='\n# === engine, fuel system and electrical'
import re
MAP={'ill1':'ill1a1','illa1':'ill1a1','ill5':'ill5a5b5','illa5':'ill5a5b5','illb5':'ill5a5b5','ill7':'ill7a7','illa7':'ill7a7','ill56':'ill56a56','illa56':'ill56a56'}
OUT=[re.sub(r'\[(ill[ab]?\d+),',lambda m:'['+MAP.get(m[1],m[1])+',',o) for o in OUT]
s=open(f).read().split(M)[0].rstrip()
open(f,'w').write(s+'\n'+M+' (read 31 Dec 2026: every M, K and E page) ===\n'+'\n\n'.join(OUT)+'\n'); print(len(OUT),sum(o.count('- {what') for o in OUT))
