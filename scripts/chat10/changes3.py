# Chat 10, third sitting: "What changed" for the body, frame and general entries.
# Takes each part's rows from the histories the site already shows (site-before), so none is lost.
import json,re,glob,sys
src=open('/home/claude/save/scripts/chat10/changes.py').read().split('# --- rear axle (ill30) ---')[0]
exec(src)
def link(pg):
    l,n=pg.split(); n=int(n); b='progref4061' if n<200 else 'progref6268'
    return f'{b}-p/{l.lower()}{(n%200+1)//2:03d}.html'
ROW={}; HIST={}
one=lambda s:re.sub(r'\s+',' ',str(s or '')).strip()
for f in glob.glob('/home/claude/work/site-before/parts/*.html'):
    m=re.search(r'<script[^>]*type="application/json"[^>]*>(.*?)</script>',open(f).read(),re.S)
    if not m: continue
    d=json.loads(m[1]); pg=re.sub(r'.*/|\.html','',f)
    for r in d.get('rows') or []:
        r['sheet']=r['id'].split('-')[0]; r['page']=pg; ROW[r['id']]=r
        if r.get('hist'): HIST[r['id']]=[s['id'] for v in d['hist'][r['hist']]['versions'] for s in v['s']]
def sheet(page):
    return next((r['sheet'] for r in ROW.values() if r['page']==page))
SH={p:sheet(p) for p in {r['page'] for r in ROW.values()}}
def find(page,pn):
    h=[i for i,r in ROW.items() if r['sheet']==SH[page] and r['pn']==pn]
    if not h: raise SystemExit(f'no row {page} {pn}')
    return h
def frm(i):
    r=ROW[i]
    if i.startswith('bt'): return -1
    x=[a['f'] for a in (r.get('ranges') or []) if a.get('f')]
    a=one(r.get('a'))
    m=re.search(r'from Chassis(?: No\.)? (20 ?[–-] ?)?(\d[\d ]*)',a)
    if m: 
        n=int(m[2].replace(' ','')); return n if n<2e8 else (n//1000000%10)*10**7+n%10**6
    return min(x) if x else 0
USED={}
def rows_of(ids):
    out=[];seen=set()
    for i in ids:
        r=ROW[i]; k=(r['sheet'],r['pn'])
        if k in seen: continue
        seen.add(k); same=[j for j,q in ROW.items() if (q['sheet'],q['pn'])==k]
        if len(same)==1: out.append([k[0],k[1]])
        elif all(j in ids for j in same): out.append([k[0],k[1],'*'])
        else:
            t=one(f"{r['d']} {r.get('tm') or ''} {r.get('a') or ''}")
            hit=[j for j in same if t in one(f"{ROW[j]['d']} {ROW[j].get('tm') or ''} {ROW[j].get('a') or ''}")]
            assert all(j in ids for j in hit),(k,t); out.append([k[0],k[1],t+('*' if len(hit)>1 else '')])
    return out
def P(part,seeds,v,only=False):
    """seeds: (page, pn) or (page, pn, words in the row). Adds every row the site already shows in their histories."""
    ids=[]
    for s in seeds:
        h=find(s[0],s[1])
        if len(s)>2: h=[i for i in h if s[2] in one(ROW[i]['d']+' '+str(ROW[i].get('a') or ''))] or 1/0
        for i in h:
            for j in ([i] if only else HIST.get(i,[i])):
                if j not in ids: ids.append(j)
            if i not in ids: ids.append(i)
    ids=sorted(ids,key=lambda i:(0 if i.startswith('bt') else 1,frm(i),i))
    if ids and any(i.startswith('bt') for i in ids):  # keep the order of the 1950-54 rows as the site had it
        b=[j for i in ids for j in HIST.get(i,[]) if j.startswith('bt')]; b=list(dict.fromkeys(b+[i for i in ids if i.startswith('bt')]))
        ids=[i for i in b if i in ids]+[i for i in ids if not i.startswith('bt')]
    for i in ids:
        if i in USED: raise SystemExit(f'CLASH {part}: {i} {ROW[i]["pn"]} already in {USED[i]}')
        USED[i]=part
    E(part,rows_of(ids),v=v)
def S(*c,since,note=None,check=None): return V(since,list(c),note,check)
def fam(part,page,base,chg,note=None,check=None,words=None):
    """All rows of one number (its first 9 digits) on a drawing; chg: {first chassis: (since, [changes])}"""
    sh=SH[page]; ids=[i for i,r in ROW.items() if r['sheet']==sh and (r['pn'] or '').startswith(base) and (not words or words in r['d'])]
    assert ids,(part,base)
    allids=list(dict.fromkeys([j for i in ids for j in HIST.get(i,[i])]+ids)); v={}
    for i in sorted(ids,key=frm):
        r=ROW[i]
        for f,(since,cs) in chg.items():
            if abs(frm(i)-f)<=1 and r['pn'] not in v: v[r['pn']]=V(since,cs,note,check)
    assert v,(part,base,[ (ROW[i]['pn'],frm(i)) for i in ids])
    P(part,[(ROW[i]['page'],ROW[i]['pn']) for i in allids] if not words else [(ROW[i]['page'],ROW[i]['pn'],words) for i in ids],v)
# dates used more than once
J53=('2 Jan 53','20-041 712'); L59=('8 Aug 59','501 707'); D60=('29 Dec 60','705 620'); JUL61=('31 July 61','802 986'); JUL62=('30 July 62','971 550'); BAR=('30 Oct 62','1 019 925'); LOU=('6 Mar 63','1 080 104')
DOOR=('18 Dec 63','1 222 026'); A65=('2 Aug 65','216 000 001'); P65=('2 Aug 65','266 000 002'); AUG66=('1 Aug 66','217 000 001'); JUL58=('31 July 58','375 089'); AUG58=('29 Aug 58','384 816'); MIR=('3 Feb 65','215 099 006'); ROOF=('4 Mar 64','1 260 107'); AMB=('18 Dec 63','1 218 059'); TUBE=('25 Nov 57','306 726')
SPARE=('31 Oct 50','20-005 001'); SEAT=('27 Oct 60','673 946')
NEW='New with this change.'; NL='The parts list puts this change at chassis '
# ---------------- frame (ill34) ----------------
LEV=C('Gear and hand brake levers','150 mm further forward',None,'R 15'); LV='Another page of the book gives 28 August 1959 for the same chassis number.'
for s,a,b in(('left','211 703 021','211 703 021 A'),('right','214 703 022','211 703 022 A')):
    P(f'Side member, front, {s}',[('ill34',a)],{a:V(None,[C('Side member','raised under the floor plate',None,'R 5','21 Feb 51','20-010 581'),C('Above the front axle','a reinforcing plate',None,'R 9','14 Nov 53','20-066 434')]),b:S(C('Front end','new shape',None,'R 10'),since=MAR55)})
P('Front end support (LHD)',[('ill34','211 703 071 B')],{'211 703 071 B':S(C('Support','raised under the floor plate',None,'R 5'),since=('21 Feb 51','20-010 581'),check='The parts list prints chassis 20-10 518, which looks like the same number with two digits swapped.')})
P('Engine mounting frame with side member',[('ill34','211 703 051 B')],{'261 703 051':V(None,[C('Cross tube for the engine','a new gusset plate that follows the bend',None,'R 7','13 Oct 52','20-035 233'),C('Cross tube for the engine','a U-shaped reinforcement',None,'R 10','9 June 54','20-086 419')]),'211 703 051 B':V(None,[C('Engine and transmission supports','U-section arms and cross members','tubes','R 11','20 Apr 56','178 004')],'The body pages give this change a month earlier: 19 March 1956, chassis 169 193.')})
for s,n in(('left','621'),('right','622')):
    P(f'Jack socket, front {s}',[('ill34','211 703 '+n)],{'211 703 '+n:V(None,[C('Fixed to','the front cross member','the floor plate','R 6','24 Aug 51','20-015 938'),C('Socket','stronger',None,'A 11','24 Aug 51','20-015 938'),C('Socket','two more grooves pressed in',None,'A 225','18 May 65','215 156 147')])})
P('Jack socket, rear',[('ill34','211 703 631')],{'211 703 631':V(None,[C('Socket','stronger',None,'A 11','24 Aug 51','20-015 938'),C('Socket','two more grooves pressed in',None,'A 225','18 May 65','215 156 147')],'VW doesn’t say whether these changes were at the front, the rear or both.')})
HOSE=[C('Shoulder at the end','stronger',None,'R 16','9 Sept 59','507 403'),C('Protected by','a 60 mm rubber hose',None,'R 205','28 Dec 65','216 081 788')]
P('Guide tube, clutch cable (LHD)',[('ill34','211 703 517 B')],{'211 703 517':V(None,[C('Route','in the wheel arch, with a holder',None,'R 3','22 May 50','20-000 627'),C('Route','in the curve of the side member','in the wheel arch','R 3','12 June 50','20-000 838'),C('Route','straight through the cross members','in the curve of the side member','R 5','15 Mar 51','20-011 368')]),'211 703 517 B':V(None,HOSE)})
P('Guide tube, clutch cable (RHD)',[('ill34','214 703 517 B')],{'214 703 517 B':V(None,HOSE)})
SEP=C('Front seats','separate','a bench','A 204')
P('Seat box',[('ill34','211 703 601 D'),('ill34','211 703 599 D'),('ill34','214 703 599 C')],{'211 703 599':V(None,[C('Fresh air and heating cables','run through the seat box',None,'R 5','22 June 51','20-014 685')]),'211 703 599 D':S(SEP,since=JUL62),'214 703 599 C':S(SEP,since=JUL62)})
# ---------------- bumpers (ill35) ----------------
B58='The parts list starts it at chassis 385 000.'
st=lambda w:S(C(w,'stronger',None,'A 41'),since=AUG58,check=B58)
P('Bumper, front',[('ill35','211 707 105 D')],{'211 707 105 D':st('Bumper')})
P('Bumper, front, with guard',[('ill35','213 707 105 B')],{'213 707 105 B':S(C('Bumper','stronger, with bows, for the USA and some other countries',None,'A 41'),since=('29 Aug 58','384 875'),check=B58)})
P('Bracket, front bumper, left',[('ill35','211 707 135 B')],{'211 707 135 B':st('The bumper it holds')})
P('Bracket, front bumper, right',[('ill35','211 707 136 B')],{'211 707 136 B':st('The bumper it holds')})
P('Bumper, rear',[('ill35','211 707 305'),('ill35','261 707 305'),('ill35','211 707 305 B')],{'211 707 171':V(('10 Mar 53','20-047 102'),[C('Micro Bus De Luxe','a bumper at the rear too','at the front only','A 18')]),'211 707 305':V(('21 Dec 53','20-069 409'),[C('Delivery Van, Kombi and Micro Bus','a rear bumper','none','A 22')]),'261 707 305':V(('1 Apr 54','20-079 856'),[C('Pick-up','a rear bumper','none','A 22')]),'211 707 305 B':V(AUG58,[C('Bumper','stronger',None,'A 41'),C('Rear bumper','the same for every bus, Pick-up included',None,'A 50','5 Jan 60','554 147')],check=B58)})
# ---------------- levers and cables (ill36) ----------------
P('Rubber boot, gear lever',[('ill36','111 711 115 A')],{'111 711 115 A':V(None,[C('Shape and material','changed on part of production',None,'R 15','17 July 59','491 959'),C('Made of','plastic','rubber','R 16','9 Nov 59','531 959')])})
P('Gear lever',[('ill36','211 711 121')],{'211 711 121':V(None,[C('Collar','wider',None,'R 3','5 June 50','20-000 723')]),'211 711 121 A':S(C('Lever','150 mm further forward',None,'R 15'),C('Lower end','changed, with a dowel pin, spring and ball',None,'R 15'),since=L59,check=LV)})
REC=C('Coupling end','two recesses; the coupling is fitted from below',None,'R 10',*MAR55)
P('Gear change rod, front',[('ill36','211 711 155')],{'211 711 155':V(None,[REC]),'214 711 155':S(C('Gear lever','150 mm further forward',None,'R 15'),since=L59)})
P('Gear change rod, rear',[('ill36','214 711 171')],{'214 711 171':V(None,[REC,C('Rod','runs in a tube, in plastic bushes',None,'A 37',*TUBE)])})
P('Coupling, gear change rod (at the transmission)',[('ill36','111 711 175 A')],{'111 711 175 A':V(None,[C('Hub','cylindrical bore',None,'R 8','5 Mar 53','20-046 792'),C('Rubber','softer: 50 + 10 Shore','60 + 10 Shore','R 13','2 June 58','361 220'),C('Screws','each secured separately','secured together','R 13','2 June 58','361 220')],check='The bus has two couplings. VW doesn’t say which one it means; only this one has rubber in the book’s description.')})
OUT[-1]=OUT[-1].replace('The bus has two couplings. VW doesn’t say which one it means; only this one has rubber in the book’s description.','The bus has two couplings, and VW doesn’t say which one it means. Compare yours before you order.')
P('Sealing sleeve, gear change rod, rear',[('ill36','211 711 167 A')],{'211 711 167 A':S(C('Rod','runs in a tube, sealed at both ends with these sleeves',None,'A 37'),since=TUBE,note=NEW)})
P('Guide tube, gear change rod, rear',[('ill36','211 711 195')],{'211 711 195':S(C('Rod','runs in this tube',None,'A 37'),since=TUBE,note=NEW)})
P('Guide bush, gear change rod, rear',[('ill36','211 711 185 A')],{'211 711 185 A':S(C('Rod','runs in a tube, with a plastic bush at each end',None,'A 37'),since=TUBE,note=NEW)})
P('Guide, gear change rod',[('ill36','111 701 255 B')],{'111 701 255 B':V(None,[C('Web','stronger',None,'R 10','1 July 54','20-088 081')])})
P('Sleeve, gear change rod guide',[('ill36','111 701 259 A')],{'111 701 259 A':V(('9 Aug 60','631 071'),[C('Guide at the front','a plastic sleeve','a leaf spring','R 16'),C('Plastic','with silicone in it',None,'R 17','31 Oct 61','834 886')],NEW)})
P('Leaf spring, gear change rod, front',[('ill36','211 711 209')],{'211 711 209':V(None,[C('Guide at the front','a plastic sleeve','this leaf spring','R 16','9 Aug 60','631 071')],'No longer fitted after this change.')})
LONG=C('Hand brake lever','longer','short','R 8')
P('Hand brake lever',[('ill36','211 711 305 A'),('ill36','211 711 305 B')],{'211 711 305 A':V(J53,[LONG,C('Between button and spring','a rubber pad',None,'R 10','6 May 54','20-083 499'),C('Lever','150 mm further forward',None,'R 15',*L59)]),'211 711 305 B':V(None,[C('Cover','PVC','sheet steel','R 201','8 Dec 62','1 040 288')],'VW doesn’t say why the number changed.')})
for t,a in(('Rod, hand brake pawl','211 711 325'),('Sector, hand brake','211 711 339'),('Pin, hand brake lever','211 711 341 A')):
    P(t,[('ill36',a)],{a:S(C('The lever it fits','longer','short','R 8'),since=J53)})
P('Link, hand brake',[('ill36','211 711 345 A')],{'211 711 345 A':S(C('Link','changed, with the lever 150 mm further forward',None,'R 15'),since=L59,check=LV)})
P('Choke cable',[('ill36','211 711 505 B')],{'211 711 505 B':S(C('Cover','a plastic (Mipolam) hose over the whole length',None,'R 8'),since=J53)})
P('Heating cable',[('ill36','211 711 629 A'),('ill36','211 711 629 B')],{'211 711 629 A':S(C('Cable','runs through the seat box',None,'R 5'),C('Worked by','a turning knob','a pull handle','R 5'),since=('22 June 51','20-014 685'))})
P('Knob, heating cable',[('ill36','113 711 623 A')],{'113 711 623 A':V(('22 June 51','20-014 685'),[C('Knob','turns','pulls','R 5'),C('Bottom','flatter',None,'R 9','26 Aug 53','20-059 347'),C('Lettering','none',None,'R 10','4 Dec 53','20-068 536')],'The Micro Bus lost the lettering a month earlier, from chassis 20-065 521.')})
P('Spindle, heating cable',[('ill36','111 711 671 A')],{'111 711 671 A':S(C('Heating worked by','a knob on this spindle','a pull knob','R 8'),since=J53,check='Another page of the book has the turning knob from 22 June 1951, chassis 20-014 685.')})
for n in('211 711 705','211 711 705 A','261 711 705'):
    P('Fuel tap cable'+{'211 711 705':' (2765 mm)','211 711 705 A':' (2815 mm)','261 711 705':' (Pick-up)'}[n],[('ill36',n)],{n:V(None,[C('Wire','1.5 mm thick','1.25 mm','R 11','2 May 55','20-126 703')])},only=True)
# ---------------- pedals (ill37) ----------------
P('Brake pedal (LHD)',[('ill37','211 721 139')],{'211 721 139':V(None,[C('Eye','recessed by 2–2.5 mm',None,'R 7','8 Nov 52','20-038 114')])})
NAR=[C('Lever','narrower',None,'R 7','13 Nov 52','20-038 475'),C('Foot rest','covered with rubber',None,'A 17',*J53)]
P('Accelerator pedal (LHD)',[('ill37','211 721 603')],{'211 721 509':V(None,NAR),'211 721 603':S(C('Pedal','changed, with the front end of the frame',None,'R 10'),since=MAR55)})
P('Accelerator pedal (RHD)',[('ill37','214 721 603')],{'214 721 509':V(None,NAR),'214 721 603':S(C('Pedal','changed, with the front end of the frame',None,'R 10'),since=MAR55)})
P('Return spring, accelerator pedal (LHD)',[('ill37','211 721 549')],{'211 721 549':V(None,[C('Strength','0.77 kg','0.57 kg','R 9','30 June 53','20-055 958'),C('Working coils','17','22','R 9','30 June 53','20-055 958')])})
P('Clevis pin, accelerator cable',[('ill37','111 721 529 A')],{'111 721 529 A':V(None,[C('Collar','2 mm thick','3 mm','R 9','26 May 53','20-053 322')])})
P('Accelerator cable (LHD)',[('ill37','211 721 555'),('ill37','211 721 555 A')],{'211 721 555':V(None,[C('Spring','in a guide sleeve',None,'R 5','9 Feb 51','20-009 940')])})
EYE=C('Eye','0.2 mm wider','5.1 mm','R 207','23 Sept 66','217 023 206'); THR=C('Thread','7 mm','6 mm','R 16','30 Nov 59','539 286'); BOL=C('Threaded end','6 mm longer',None,'R 11','15 Nov 57','304 950')
P('Clutch cable (LHD)',[('ill37','211 721 335 C')],{'211 721 335 B':V(None,[C('Length','3048 mm','3038 mm','R 11','25 June 55','20-134 606'),BOL,EYE]),'211 721 335 C':V(None,[THR])},only=False)
OUT[-1]=OUT[-1].replace('    "211 721 335 B":\n','    "211 721 335 B":\n      note: "The parts list gives 3116 mm for this cable, so it seems to measure it another way."\n')
OUT[-1]=OUT[-1]
P('Clutch cable (RHD)',[('ill37','214 721 335 A')],{'214 721 335 A':V(None,[BOL,EYE]),'211 721 335 B':V(None,[THR])})
P('Adjusting nut, clutch cable',[('ill37','111 721 349 A')],{'111 721 349 A':S(C('Thread on the cable','7 mm','6 mm','R 16'),since=('30 Nov 59','539 286'))})
P('Bolt, clutch cable',[('ill37','211 721 351')],{'211 721 351':V(None,[C('Held by','a clamp riveted to it','a washer and split pin','R 14','13 Aug 58','378 686')])})
FREE=C('Pedals','need no greasing',None,'R 17',*JUL61)
P('Bush, clutch pedal (LHD)',[('ill37','211 721 153 B','from Chassis')],{'211 721 153 B':V(None,[FREE])},only=True)
P('Bush, brake pedal lever',[('ill37','211 721 153 C')],{'211 721 153 C':V(None,[FREE])})
P('Clutch pedal lever (LHD)',[('ill37','211 721 319 A')],{'211 721 319 A':V(None,[C('Bearing','with a grease nipple',None,'R 16','14 Oct 59','521 590')])})
P('Felt, pedals',[('ill37','211 721 383 B')],{'211 721 383 B':S(C('Floor board at the pedals','changed, with the levers 150 mm further forward',None,'R 15'),since=L59,check=LV)})
P('Push rod, master cylinder (22.2 mm)',[('ill37','211 721 205 D')],{'211 721 205 D':V(None,[C('Thread','printed as M 8 x 15','M 8','R 203','14 Jan 64','1 229 874')],check='“M 8 x 15” is probably a misprint. Measure the thread of your old rod.')})
# ---------------- body panels (ill38, A38, B38, C38) ----------------
LOW=C('Hinges of the load doors','shorter, and the upper one lower down',None,'A 55'); RIB=C('Rear wheel arch','larger, with a rib',None,'A 204'); BEND=C('Locking bars of the load doors','bent more at the ends',None,'A 205'); IN=C('Air slots','pressed inwards','outwards','A 207')
SIDE={705620:(D60,[LOW]),971550:(JUL62,[RIB]),1019925:(BAR,[BEND]),1080104:(LOU,[IN])}
NAMES={'211 809 031':'Side panel, left (Delivery Van)','213 809 031':'Side panel, left, with doors (Delivery Van)','221 809 031':'Side panel, left (Micro Bus, Kombi)','223 809 031':'Side panel, left, with doors (Micro Bus, Kombi)','241 809 031':'Side panel, left (Micro Bus De Luxe)','211 809 032':'Side panel, right (Delivery Van)','213 809 032':'Side panel, right (Delivery Van, RHD)','221 809 032':'Side panel, right (Micro Bus, Kombi)','223 809 032':'Side panel, right (Micro Bus, Kombi, RHD)'}
for b in('211 809 031','213 809 031','221 809 031','223 809 031','241 809 031','211 809 032','213 809 032','221 809 032','223 809 032','241 809 032'):
    fam(NAMES.get(b,f'Side panel {b}'),'illa38',b,SIDE)
for b in('221 809 101','224 809 101','221 809 102','224 809 102'): fam(f'Side panel, lower part, {b}','illa38',b,SIDE)
for b in('214 809 173','211 809 173','211 809 174','214 809 174','244 809 175','224 809 175','221 809 176','241 809 176','244 809 176'):
    fam(f'Side panel, upper part, {b}','illa38',b,{705620:(D60,[LOW]),1080104:(LOU,[IN])})
fam('Side panel, upper part, right, with partition','ill62','211 809 174',{705620:(D60,[LOW])})
SLOT=C('Air slots','in the side panel, and more of them','in the rear corner panel','A 227')
for b,t in(('261 809 041','Pick-up, left'),('264 809 041','Pick-up RHD, left'),('261 809 042','Pick-up, right'),('264 809 042','Pick-up RHD, right')): fam('Side panel, '+t,'illb38',b,{971550:(JUL62,[RIB]),60000001:(P65,[SLOT])})
for b,t in(('265 809 041','left'),('265 809 042','right')): fam('Side panel, rear, double cab, '+t,'ill59',b,{971550:(JUL62,[RIB]),60000001:(P65,[SLOT])})
for s,n in(('left','355'),('right','356')): P(f'Rear corner panel, {s}, without air slots (Pick-up)',[('illb38',f'261 813 {n} E')],{f'261 813 {n} E':S(C('Air slots','moved to the side panel','in this panel','A 227'),since=P65,note=NEW)})
for b,t in(('211 809 341','left'),('211 809 342','right')): fam('Strut, side panel, rear, '+t,'illa38',b,{1080104:(LOU,[C('Side panel','with air slots pressed inwards','outwards','A 207')])})
fam('Hinge pillar, load door, left','illa38','244 809 321',{705620:(D60,[LOW])}); fam('Hinge pillar, load door, right','illa38','241 809 322',{705620:(D60,[LOW])})
P('Threaded plate, load door hinge',[('illa38','211 809 289')],{'211 809 289':S(LOW,since=D60,note=NEW)})
for b,t in(('211 801 411','Reinforcement, lower retainer'),('211 809 581','Sill, load doors'),('214 817 535','Roof frame, center, left'),('211 817 536','Roof frame, center, right')): fam(t,'ill38',b,{1019925:(BAR,[BEND])})
CABL=C('Locks of the cab doors','changed',None,'A 55'); ROT=C('Lock of the cab door','a new rotary latch',None,'A 237'); KEY=C('Keys','a one-key system',None,'A 237')
P('Lock pillar, left',[('ill38','211 809 251 D')],{'211 809 251 D':S(ROT,since=AUG66)})
P('Lock pillar, right',[('ill38','211 809 252 E'),('illa38','211 809 252 G')],{'211 809 252 E':S(CABL,since=D60),'211 809 252 G':S(ROT,since=AUG66)})
P('Floor plate, rear cross member',[('illa38','211 801 361 A')],{'211 801 361 A':S(C('Gear change rod','passes through in a tube',None,'A 37'),since=TUBE)})
P('Floor plate, cab (LHD)',[('illa38','211 801 051 H')],{'211 801 051 H':S(C('Front part','slopes up','flat','A 24'),since=MAR55)})
P('Floor plate, cab (RHD)',[('illa38','214 801 051 E')],{'214 801 051 B':S(C('Front part','slopes up','flat','A 24'),since=MAR55),'214 801 051 E':S(LEV,since=L59,check=LV)})
P('Floor plate, rear',[('illa38','211 801 551 A')],{'211 801 551 A':V(MAR55,[C('Height of the engine compartment','480 mm','780 mm','A 25'),C('Load floor','14 rubber grommets against water',None,'A 54','3 Oct 60','660 509')])})
DASH=S(C('Instrument panel','runs the whole width, with an ashtray, a place for a radio and a shelf',None,'A 25'),since=MAR55)
P('Instrument panel (LHD)',[('illa38','211 805 051 M')],{'211 805 051 M':DASH}); P('Instrument panel (RHD)',[('illa38','214 805 051 M')],{'214 805 051 M':DASH})
SHELF=V(MAR55,[C('Shelf','below the new instrument panel',None,'A 25'),C('Edge','deeper and rounder',None,'A 56','11 Apr 61','761 997')],NEW)
P('Parcel shelf (LHD)',[('illa38','211 805 207')],{'211 805 207':SHELF}); P('Parcel shelf (RHD)',[('illa38','214 805 207')],{'214 805 207':SHELF})
P('Head lamp housing',[('ill38','211 805 265 B')],{'211 805 265 B':V(None,[C('Housing','flatter, for more leg room',None,'A 206','12 Dec 62','1 042 996')])})
TAIL=C('Tailgate and its window','larger',None,'A 212'); T=lambda *c:V(AUG63,list(c),check=PL)
RF=C('Roof','overhangs at the front, with the ventilation built in',None,'A 26')
P('Roof',[('ill38','211 817 031 A')],{'221 801 701 b':V(('31 Oct 50','20-005 050'),[C('Rain gutter','10 mm high all round, with 4 drains',None,'A 7')]),'211 817 031 A':S(RF,since=MAR55),'211 817 031 B':T(TAIL)})
P('Roof, for a sliding roof',[('illa38','225 817 031 A')],{'225 817 031 A':S(RF,since=MAR55),'225 817 031 B':T(TAIL)})
P('Roof with skylights',[('illa38','241 817 031 A')],{'241 817 031 B':T(TAIL)})
P('Handle, roof air flap',[('illa38','211 817 847')],{'211 817 847':V(None,[C('Flap','holds in four positions',None,'A 48','24 Aug 59','499 515')])})
P('Spring washer, roof air flap',[('illa38','211 817 851')],{'211 817 851':S(C('Handle held by','a spring washer','a pressure spring','A 48'),since=('24 Aug 59','499 515'))})
LID=lambda w:S(C(w,'springs with rollers','a simple stay','A 215'),since=DOOR,note=NEW)
P('Guide plate, engine lid spring',[('illa38','211 813 452')],{'211 813 452':LID('The lid is held up by')}); P('Guide plate, side panel lid spring',[('illa38','261 813 533')],{'261 813 533':LID('The lid is held up by')})
PUSH=C('Lock of the engine lid','a push button','a T-handle','A 226')
P('Lock plate, engine lid',[('illc38','211 813 259 B')],{'211 813 259 B':S(PUSH,since=A65,note=NEW)})
for p,s in(('illa38','241 813 356'),): pass
P('Fuel tank support',[('bt25','211 801 375')],{'211 801 375 a':S(C('Support','new shape',None,'A 7'),C('Spare wheel','lies flat above the engine',None,'A 7'),since=SPARE)})
# ---------------- lids (ill39, ill39a) ----------------
P('Engine lid',[('ill39','211 827 025 E')],{'211 827 025 E':S(PUSH,since=A65)})
P('Hinge stay, engine lid (to March 1955)',[('ill39','211 827 361'),('ill39','271 827 361')],{'211 827 361':S(C('Stay','new shape, because the spare wheel lies above the engine',None,'A 7'),since=SPARE)})
P('Lock, engine lid',[('ill39','113 827 503')],{'113 827 503':S(PUSH,since=A65)})
P('Lock, engine lid (with key)',[('ill39','113 827 503 A')],{'113 827 503 A':S(PUSH,since=A65)})
P('Handle, engine lid',[('ill39','113 827 507 A')],{'113 827 507 A':S(PUSH,since=A65,note=NEW)})
P('Spring, engine lid',[('ill39','211 827 401')],{'211 827 401':LID('The lid is held up by')}); P('Spring, side panel lid',[('ill39a','211 827 401')],{'211 827 401':LID('The lid is held up by')}); P('Spring, lids (high roof van)',[('ill63','261 827 401')],{'261 827 401':LID('The lid is held up by')})
P('Lid, side panel (Pick-up)',[('ill39a','261 829 061 C')],{'261 829 061 C':S(C('The lid is held up by','springs with rollers','a simple stay','A 215'),since=DOOR)})
OPEN=C('Opening','900 mm wide and 725 mm high',None,'A 24'); PB=C('Lock','a push button',None,'A 212'); GRIP=C('Push button','with a grip','without','A 237'); TB=C('Held up by','a torsion bar','a stay','A 212')
P('Tailgate',[('ill39a','211 829 105'),('ill39a','241 829 105'),('ill39a','211 829 105 Q')],{'211 829 105':S(OPEN,since=MAR55),'241 829 105':S(OPEN,since=MAR55),'211 829 105 Q':T(TAIL,PB,TB)})
P('Tailgate without window',[('ill39a','211 829 105 G')],{'211 829 105 A':S(OPEN,since=MAR55),'211 829 105 G':T(C('Tailgate','larger',None,'A 212'),PB,TB),'211 829 105 M':S(GRIP,since=AUG66)})
P('Stay, tailgate',[('ill39a','361 827 361')],{'361 827 361':T(TAIL,TB,C('Bearing bush','new material',None,'A 233','23 May 66','216 159 439'))})
HI=V(AUG63,[TAIL,C('Short arm','68 mm longer',None,'A 224','7 Apr 65','215 136 525'),C('Hinge bearing','new material',None,'A 233','29 Apr 66','216 145 358')],NEW,PL)
for s,n in(('left','301'),('right','302')): P(f'Hinge, tailgate, {s}',[('ill39a','361 827 '+n)],{'361 827 '+n:HI})
for s,n in(('left','331'),('right','332')): P(f'Torsion bar, tailgate, {s}',[('ill39a',f'211 829 {n} A')],{f'211 829 {n} A':V(AUG63,[TB],NEW,PL)})
P('Lock, tailgate',[('ill39a','211 829 211 C')],{'211 829 211 C':T(PB),'211 829 211 D':S(GRIP,since=AUG66)})
P('Push button, tailgate',[('ill39a','211 829 231 C')],{'211 829 231 C':V(AUG63,[PB],NEW,PL)})
P('Handle with lock, tailgate',[('ill39a','211 829 231 G')],{'211 829 231 G':S(GRIP,since=AUG66)})
P('Lock cylinder, tailgate',[('ill39a','211 837 217 D')],{'211 837 217 D':T(PB),'211 837 217 F':S(GRIP,KEY,since=AUG66)})
P('Striker plate, tailgate',[('ill39a','211 829 221 B')],{'211 829 221 B':T(TAIL,PB)},only=False)
P('Weatherstrip, tailgate',[('ill39a','211 829 193 A')],{'211 829 193 A':T(TAIL)})
WIDE=C('Rear flap','larger: 1230 × 730 mm',None,'A 215'); AM=lambda *c:S(*c,since=AMB)
P('Rear flap with extension (Ambulance)',[('ill39a','271 829 023 A')],{'271 829 023 A':AM(WIDE)})
P('Rear flap (Ambulance)',[('ill39a','271 829 031 E')],{'271 829 031 E':AM(WIDE)})
P('Support, rear flap (Ambulance)',[('ill39a','271 829 181 C')],{'271 829 181 C':V(None,[C('Flap held by','hinged supports','chains','A 207','18 Mar 63','1 081 736')],check='The parts list shows this support from March 1955. VW’s list of changes has chains until March 1963.'),'271 829 181 E':AM(WIDE)})
P('Support, rear flap with extension (Ambulance)',[('ill39a','271 829 181 D')],{'271 829 181 F':AM(WIDE)})
P('Spring, flap support, left (Ambulance)',[('ill39a','271 829 349 A')],{'271 829 349 A':AM(WIDE)}); P('Spring, flap support, right (Ambulance)',[('ill39a','271 829 350 A')],{'271 829 350 A':AM(WIDE)})
P('Weatherstrip, rear flap, lower (Ambulance)',[('ill39a','271 829 285 B')],{'271 829 285 B':AM(WIDE)})
P('Lock, side panel lid (Pick-up)',[('ill39a','261 829 561 B')],{'261 829 561 B':S(C('Lock','a rotary latch with a key','a case lock with a square key','A 237'),since=AUG66)})
P('Striker plate, side panel lid (Pick-up)',[('illa38','261 801 415')],{'261 801 415':S(C('Lock of the lid','a rotary latch','a case lock','A 237'),since=AUG66,note=NEW)})
P('Flap, fuel filler',[('ill39a','211 829 605')],{'211 829 605':S(C('Held shut by','a spring catch','a lock with a square key','A 237'),since=AUG66)})
# ---------------- doors (ill40) ----------------
BTN=C('Outside handle','a push button',None,'A 215'); STR=C('Door held open by','a check strap',None,'A 215'); REC2=C('Handle recess','deeper',None,'A 55')
for s,n in(('left','214 831 051'),('right','211 831 052')):
    a,b={'left':('214 831 051 A','214 831 051 D'),'right':('211 831 052 B','211 831 052 F')}[s]
    P(f'Cab door, {s}',[('ill40',a),('ill40',b)],{a:V(None,[C('Door','reinforced inside',None,'A 25',*MAR55),REC2[:4]+D60]),b:V(DOOR,[BTN,STR,C('Lower hinge reinforcement','1.5 mm thick','1.0 mm','A 223','27 Jan 65','215 097 422')])})
P('Hinge, cab door, lower left',[('ill40','211 831 411')],{'211 831 411':V(None,[C('Hinge','stiffened with 2 beads',None,'A 8','8 Feb 51','20-009 900')])}); P('Hinge, cab door, lower right',[('ill40','211 831 412')],{'211 831 412':V(None,[C('Hinge','stiffened with 2 beads',None,'A 8','8 Feb 51','20-009 900')])})
P('Pin, cab door hinge',[('ill40','211 831 421')],{'211 831 421':V(None,[C('Treated with','molybdenum disulphide','oil','A 201','14 Feb 62','904 316')])})
LUB=[BTN,C('Lubrication hole','added',None,'A 224','16 Feb 65','215 108 049'),C('Greased with','special lock grease (G 4)',None,'A 230','7 Sept 65','216 023 969'),C('Latch','a new rotary latch',None,'A 237',*AUG66)]
P('Lock, cab door, left',[('ill40','211 837 015 B'),('ill40','211 837 015 C'),('ill40','211 837 015 F')],{'211 837 015 C':S(C('Lock and handle','changed',None,'A 55'),since=D60),'211 837 015 F':V(DOOR,LUB)})
P('Lock, cab door, right',[('ill40','211 837 016 B'),('ill40','211 837 016 C'),('ill40','211 837 016 F')],{'211 835 066':V(None,[C('Lock','with a safety catch',None,'A 6','28 June 50','20-001 033')]),'211 837 016 C':S(C('Lock and handle','changed',None,'A 55'),since=D60),'211 837 016 F':V(DOOR,LUB)})
P('Remote control, cab door lock, left (LHD)',[('ill40','211 837 021')],{'211 837 021':V(None,[C('Rod','protected by a stop',None,'A 203','25 May 62','951 103')])})
P('Remote control, cab door lock',[('ill40','211 837 021 A')],{'211 837 021 A':V(DOOR,[BTN,C('Inside','a fixed handle and a lever to open and lock','a door handle','A 230','19 Oct 65','216 046 096')])})
P('Outside handle with lock, cab door',[('ill40','211 837 205 D')],{'211 837 205 D':S(C('Handle and lock','changed, with a deeper recess behind',None,'A 55'),since=D60),'211 837 205 F':S(C('Handle','a push button',None,'A 215'),since=DOOR),'211 837 205 K':S(C('Lock','a new rotary latch',None,'A 237'),KEY,since=AUG66)})
P('Outside handle, cab door',[('ill40','221 837 206')],{'221 837 206':S(C('Handle and lock','changed, with a deeper recess behind',None,'A 55'),since=D60)})
LEVR=C('Inside','a lever to open and lock, beside a fixed handle','a door handle','A 230'); W2=C('Fitted with','two washers',None,'A 239','8 Aug 66','217 008 251'); O65=('19 Oct 65','216 046 096')
P('Inside handle, cab door',[('ill40','211 837 225 A'),('ill40','211 837 225 B')],{'211 837 225':V(('16 Mar 60','584 674'),[C('Made of','plastic',None,'A 51')],check='The parts list starts it a little earlier, at chassis 575 830.'),'211 837 225 B':V(O65,[LEVR,W2])})
P('Inside handle, cab door, chrome',[('ill40','241 837 225 A'),('ill40','241 837 225 B')],{'241 837 225':S(C('Made of','chromed die-cast metal, stronger',None,'A 40'),since=JUL58,note='For the Micro Bus.'),'241 837 225 B':V(O65,[LEVR,W2])})
P('Check strap, cab door',[('ill40','211 837 253')],{'211 837 253':V(DOOR,[C('Door held open by','a check strap',None,'A 215'),C('Strap','holds the door more firmly',None,'A 222','15 Oct 64','215 046 056')],NEW)})
P('Mounting, check strap, cab door',[('ill40','211 837 333')],{'211 837 333':S(C('Door held open by','a check strap',None,'A 215'),since=DOOR,note=NEW)})
for s,n,a in(('left','295','D'),('right','296','B')): P(f'Striker plate, cab door, {s}',[('ill40',f'211 837 {n} {a}')],{f'211 837 {n} {a}':S(C('Lock','a new rotary latch',None,'A 237'),since=AUG66)})
P('Rubber buffer, doors, 26 mm',[('ill40','211 841 691 B')],{'211 841 691 B':S(C('Rubber buffer','one more, on the left cab door and the left front load door',None,'A 221'),since=('21 Sept 64','215 031 090'),note=NEW)})
VW5=C('Vent windows','in both cab doors',None,'A 17')
for s,n in(('left','605'),('right','606')):
    P(f'Vent window, {s}',[('ill40',f'211 837 {n} A')],{f'211 837 {n} A':S(VW5,since=J53,note=NEW)}); P(f'Vent window, {s} (De Luxe)',[('ill40',f'241 837 {n} A')],{f'241 837 {n} A':S(VW5,since=J53,note=NEW)})
N57=('14 Nov 57','303 436'); CURL=C('Plate','curved down','curved up','A 37'); FAS=S(C('Catch','stronger',None,'A 37'),since=N57)
P('Retaining plate, vent window',[('ill40','211 837 635 A')],{'211 837 635 A':S(CURL,since=N57)})
P('Catch, vent window, left',[('ill40','111 837 640 A'),('ill40','211 837 639 A')],{'211 837 639 A':FAS}); P('Catch, vent window, right',[('ill40','111 837 639 A'),('ill40','211 837 640 A')],{'211 837 640 A':FAS})
P('Catch, vent window, left, chrome',[('ill40','241 837 639 A')],{'241 837 639 A':FAS}); P('Catch, vent window, right, chrome',[('ill40','113 837 639 A'),('ill40','241 837 640 A')],{'241 837 640 A':FAS})
TWO=S(C('Catch holes','two','one','A 25'),since=MAR55)
P('Catch, sliding window, left',[('ill40','211 837 821 A')],{'211 837 821 A':TWO}); P('Catch, sliding window, right',[('ill40','211 837 822 A')],{'211 837 822 A':TWO})
WING={705620:(D60,[LOW]),1019925:(BAR,[BEND])}
WN={'211 841 081':'front right and rear left (Delivery Van)','221 841 081':'front right and rear left (Micro Bus, Kombi)','211 841 091':'rear right and front left (Delivery Van)','221 841 091':'rear right and front left (Micro Bus, Kombi)'}
for b,t in WN.items(): fam('Load door, '+t,'ill40',b,WING)
fam('Rear door, double cab','ill60','221 841 081',{705620:(D60,[C('Hinges','shorter, and the upper one lower down',None,'A 55')]),1019925:(BAR,[BEND])})
P('Check strap, load door',[('ill40','211 841 387 A')],{'211 841 387 A':S(LOW,since=D60)})
P('Sleeve, load door hinge',[('ill40','211 841 509 B')],{'211 841 509 B':S(C('Hinges','need no oil',None,'A 55'),since=D60,note=NEW)})
P('Weatherstrip, load door, hinge side',[('ill40','211 841 823 B')],{'211 841 823 B':S(LOW,since=D60)})
SQ=C('Pin in the lock cylinder','square','round','A 231','9 Dec 65','216 073 205')
for b,t in(('211 841 631','Handle, load door'),('221 841 631','Handle, load door (Micro Bus, Kombi)')):
    v={b+' E':V(None,[SQ]),b+' H':S(KEY,since=AUG66)}
    if b[0:3]=='221': v[b+' C']=S(C('Handle','stronger, with a recess',None,'A 40'),since=JUL58,note='VW lists this for the Micro Bus. The parts list starts it at chassis 374 811.')
    P(t,[('ill40',b+' C')],v)
P('Lock cylinder, load door',[('ill40','211 841 633 B')],{'211 841 633 B':V(None,[SQ]),'211 841 633 E':S(KEY,since=AUG66)})
BARS=V(BAR,[C('Bar','bent more at the ends',None,'A 205'),C('Bar','thicker',None,'A 206','20 Nov 62','1 031 726')],check='On the Ambulance the thicker bars started at chassis 1 035 006.')
for t,a,b in(('Locking bar, load door lock, upper','211 841 661 A','211 841 661 B'),('Locking bar, load door lock, lower','211 841 665 A','211 841 665 B'),('Locking bar, load door, upper','211 841 761 A','211 841 761 B'),('Locking bar, load door, lower','211 841 765 A','211 841 765 B')): P(t,[('ill40',a),('ill40',b)],{b:BARS})
P('Plunger lock, load door',[('ill40','211 841 705 B')],{'211 841 705 B':S(C('The locking bars it works','bent more at the ends',None,'A 205'),since=BAR)})
# ---------------- glass (ill41) ----------------
P('Windshield glass',[('ill41','211 845 101 A')],{'211 845 101 A':S(C('Windshield','15 mm higher',None,'A 25'),since=MAR55)})
P('Side window fastener',[('ill41','221 847 081 A'),('ill41','221 847 081 D')],{'221 847 081 D':S(C('Shape','flatter, with plastic knobs',None,'A 59'),since=('26 Sept 61','832 733'))})
P('Side window fastener (double cab)',[('ill60','221 847 081 D')],{'221 847 081 D':S(C('Shape','flatter, with plastic knobs',None,'A 59'),since=('26 Sept 61','832 733'))})
HW=('29 May 51','20-013 282'); HWC=C('Hinged window','a new catch, and seals better',None,'A 10'); HWN='VW names this for the Kombi and the Micro Bus De Luxe (types 23 and 24).'
P('Glass, hinged side window',[('ill41','221 845 305 A')],{'221 845 305 A':S(HWC,since=HW,note=HWN)})
P('Weatherstrip, glass of the hinged side window',[('ill41','221 845 325 B')],{'221 845 325 B':S(HWC,since=HW,note=HWN)})
P('Weatherstrip, hinged side window',[('ill41','221 847 135 A')],{'221 847 135 A':V(HW,[HWC,C('Shape','changed',None,'A 28','15 Dec 55','20-158 350'),C('Shape','one more sealing lip',None,'A 54','18 Nov 60','684 381')],HWN)})
P('Corner window glass',[('ill41','241 845 401')],{'241 845 401':V(None,[C('Made of','tempered safety glass','Plexiglas','A 24','18 Feb 55','20-116 472')])})
P('Rear window glass',[('bt28','241 845 501'),('bt28','261 845 501'),('ill41','241 845 501'),('ill41','241 845 501 A'),('ill41','261 845 501','20 – 117 901'),('ill41','211 845 501 B'),('ill41','211 845 501 D')],{'211 845 501 B':V(None,[C('Made of','safety glass, in Germany','thick glass','A 32','31 Oct 56','210 840')]),'211 845 501 D':T(C('Window','larger',None,'A 212'))},only=True)
P('Rear window glass (Pick-up)',[('ill41','261 845 501','215 190 000'),('ill41','261 845 501 C')],{'261 845 501 C':S(C('Window','larger',None,'A 227'),since=P65)},only=True)
# ---------------- mirrors, trim (ill42, ill44) ----------------
P('VW sign, front',[('ill42','211 853 601 A')],{'211 853 301 a':S(C('Made of','pressed sheet metal','aluminium','A 9'),since=('10 Apr 51','20-011 868'))})
MIRR=V(MIR,[C('Mirror','larger',None,'A 223'),C('Arm','bent to the side, on rubber pads',None,'A 223'),C('Greased with','special grease','heavy duty grease','A 225','22 June 65','215 171 616')])
P('Inside mirror',[('ill42','211 857 501'),('ill42','244 857 501')],{'211 857 501':MIRR,'244 857 501':MIRR})
P('Rubber buffer, inside mirror',[('ill42','241 857 503')],{'241 857 503':S(C('Arm','on rubber pads',None,'A 223'),since=MIR,note=NEW)})
P('Mirror glass, outside (flat)',[('ill42','211 857 513')],{'211 857 513':V(None,[C('Glass','flat','curved','A 32','20 Oct 56','208 029')])})
P('Arm, outside mirror (passenger’s side)',[('ill42','211 857 527 A')],{'211 857 527 A':V(None,[C('Arm','new angle, about 60 mm lower',None,'A 34','29 Mar 57','245 501')])}); P('Arm, outside mirror (driver’s side)',[('ill42','211 857 528 A')],{'211 857 528 A':V(None,[C('Arm','new angle, about 60 mm lower',None,'A 34','29 Mar 57','245 501')])})
P('Sun visor',[('ill42','211 857 551 A')],{'211 857 551 A':V(JUL58,[C('Visor','padded',None,'A 40'),C('Mirror holder’s mounting plate','plastic','die-cast metal','A 55','20 Feb 61','735 060'),C('Passenger’s side','a visor too',None,'A 57',*JUL61)],'VW gives the padding for the Micro Bus.')})
GR='The parts list starts it a little earlier, at chassis 784 001.'; J61=('2 June 61','784 631')
GRAB=lambda:S(C('Front bench','a grab handle','a fixed rod','A 57'),since=J61,check=GR)
P('Grab handle, front seat bench',[('ill47','221 883 807')],{'221 883 807':GRAB()}); P('Grab handle, front seat bench (two persons)',[('ill47','281 883 807')],{'281 883 807':GRAB()}); P('Grab handle, folding backrest',[('ill47','221 883 809')],{'221 883 809':GRAB()})
HL=C('Head lamp housing behind it','flatter, for more leg room',None,'A 206'); HC=C('Warm air in the foot well','a new duct, with a flap worked by a lever',None,'A 216')
for t,b,x in(('left (LHD)','211 863 111',('D','E')),('left (RHD)','214 863 111',('B','C')),('right','211 863 112',('B','C'))):
    P('Lining, front panel, '+t,[('ill44',f'{b} {x[0]}')],{f'{b} {x[0]}':S(HL,since=('12 Dec 62','1 042 996'),check=NL+'1 043 451.'),f'{b} {x[1]}':S(HC,since=('14 Apr 64','1 285 211'),check=NL+'1 285 160.')})
P('Partition, cab',[('ill44','211 863 053 A')],{'211 863 053':V(None,[C('Partition of the Delivery Van','with a window',None,'A 9','20 Apr 51','20-012 343')]),'211 863 053 A':V(None,[C('Window','25 mm lower',None,'A 223',*MIR)])})
P('Clip, cab door trim panel',[('ill44','211 867 615 A')],{'211 867 615 A':S(C('Trim panel held by','clips','screws','A 215'),since=('19 Dec 63','1 222 031'))})
P('Partition, left, for the driver’s swivel seat',[('ill62','211 801 505 C')],{'211 801 505 C':S(C('Driver’s seat','slides, with a divided panel behind',None,'A 57'),since=('6 May 61','770 862'),check=NL+'767 801.')})
# ---------------- sliding roof (ill46) ----------------
FLAT=C('Handle','flat','curved','A 215')
for t,n in(('Lock, sliding roof','225 875 151 B'),('Handle, sliding roof','115 875 219'),('Escutcheon, sliding roof handle, lower','115 875 225 A'),('Escutcheon, sliding roof handle, upper','115 875 227 A')): P(t,[('ill46',n)],{n:S(FLAT,since=ROOF)})
GP=C('Guide piece','added to the guide plate',None,'A 44','11 May 59','467 279')
P('Guide plate, sliding roof, left',[('ill46','225 875 305')],{'225 875 305':V(None,[GP])}); P('Guide plate, sliding roof, right',[('ill46','225 875 306')],{'225 875 306':V(None,[GP])})
for t,n in(('front, left','709'),('front, right','710'),('rear, left','725'),('rear, right','726')): P(f'Guide bar, sliding roof, {t}',[('ill46',f'225 875 {n} B')],{f'225 875 {n} B':V(None,[C('Rail','with a sealing lip','a PVC strip','A 44','18 June 59','481 562')])})
# ---------------- seats (ill47) ----------------
SHAPE=C('Shape','changed; seat and backrest each have three positions',None,'A 54'); SC=NL+'673 616.'
TURNS=[C('Springs','3 turns','2 turns','A 22','15 May 54','20-082 000'),C('Spring wire','3.4 mm','3.2 mm','A 24','18 Oct 54','20-101 149')]
P('Frame, front seat bench',[('ill47','211 881 111 C')],{'211 881 111 B':S(C('Seat','higher and softer',None,'A 26'),since=MAR55),'211 881 111 C':S(SHAPE,since=SEAT,check=SC)})
P('Springs, front seat bench',[('ill47','211 881 305 C')],{'211 881 305':V(None,TURNS),'211 881 305 B':S(C('Seat','higher and softer',None,'A 26'),since=MAR55),'211 881 305 C':S(SHAPE,since=SEAT,check=SC)})
P('Frame, front bench backrest',[('ill47','211 881 511 B')],{'211 881 511 B':S(SHAPE,since=SEAT,check=SC)})
for t,n in(('Frame, driver’s seat','211 881 111 D'),('Frame, passenger’s seat','211 881 112'),('Springs, driver’s seat','211 881 305 D'),('Springs, passenger’s seat','211 881 306')): P(t,[('illa47',n)],{n:S(SEP,since=JUL62,note=NEW)},only=True)
P('Seat runner, outer, driver’s seat (LHD)',[('ill34','211 801 239 B'),('illa38','211 801 239 B')],{'211 801 239 B':S(SEP,since=JUL62)}); P('Seat runner, inner, driver’s seat (LHD)',[('ill34','211 801 240'),('illa38','211 801 240')],{'211 801 240':S(SEP,since=JUL62)})
P('Seat runner, inner, driver’s seat (RHD)',[('ill34','214 801 239'),('illa38','214 801 239')],{'214 801 239':S(SEP,since=JUL62)}); P('Seat runner, outer, driver’s seat (RHD)',[('ill34','214 801 240'),('illa38','214 801 240')],{'214 801 240':S(SEP,since=JUL62)})
# ---------------- ambulance (ill43, ill48), sliding door (ill61), heater (ill22a), tools (ill58) ----------------
TBL=C('Stretcher table','changed; the sliding plates are gone',None,'A 215')
P('Sliding plate, stretcher table, front',[('illa43','271 859 471 C')],{'271 859 471 C':AM(C('Stretcher table','changed, with the larger rear flap',None,'A 215'))})
P('Stretcher runner, center',[('illa43','271 859 501 A')],{'271 859 501 A':AM(C('Stretcher table','changed, with the larger rear flap',None,'A 215'))})
P('Roller, portable seat (Ambulance)',[('ill48','271 887 245')],{'271 887 245':V(None,[C('Rollers','50 mm','18 mm, like this one','A 49','7 Oct 59','511 713')],check='The parts list ends this roller earlier, at chassis 493 000.')})
P('Spring, sliding door hinge',[('ill61','211 843 395 A')],{'211 843 395 A':S(C('Spring','works at both ends','at one end','A 232'),since=('20 Jan 66','216 092 662'),check='The parts list starts it in August 1965, chassis 216 000 001.')})
P('Handle, sliding door',[('ill61','211 843 703 E')],{'211 843 703 E':V(None,[C('Guide','9 mm','6.5 mm','A 216','20 May 64','1 303 440'),C('Socket for the square rod','3 mm longer',None,'A 216','20 May 64','1 303 440'),SQ]),'211 843 703 J':V(AUG66,[KEY,C('Contact face for the handle','16.2 mm','10.2 mm','A 234','1 Aug 66','217 000 425')],check='VW names the single key for the cab door only.')})
P('Lock cylinder, sliding door',[('ill61','211 843 709 D')],{'211 843 709 B':V(None,[SQ]),'211 843 709 D':S(KEY,since=AUG66,check='VW names the single key for the cab door only.')})
RET=S(C('Fixing screws','M 8','M 6','A 241'),since=('15 Dec 66','217 073 697'),check='Another page gives the same change for chassis 217 099 526, 22 February 1967.')
for h in('211 843 742','214 843 741'): P('Retainer, sliding door'+(' (RHD)' if h[:3]=='214' else ''),[('ill61',h+' A'),('ill61',h+' C')],{h+' C':RET})
for t,n in(('Roller guide, sliding door, upper (RHD)','214 843 435 A'),('Roller guide, sliding door, upper','211 843 436 A')): P(t,[('ill61',n)],{n:V(None,[C('Roller','needs no greasing',None,'A 238',*AUG66)])})
V12=lambda:S(C('Voltage','12 V','6 V','G 205'),since=AUG66)
for t,n in(('Blower, combustion air','211 261 383'),('Fuel pump, heater','311 261 467'),('Coil, pressure regulator','211 261 523'),('Heater plug','211 261 551 A'),('Coil, heater','211 261 563 A'),('Safety switch, heater','211 261 587')): P(t+' (Eberspächer)',[('ill22a',n)],{n:V12()})
P('Jack',[('ill58','211 011 031 B')],{'211 011 031 B':V(None,[C('Housing','sheet metal','cast','G 203','19 Aug 64','265 013 016')])})
P('Spark plug wrench',[('ill58','111 012 203')],{'111 012 203':V(None,[C('Wrench','also fits the 21 mm nut of the generator pulley',None,'G 5','4 Aug 55','20-137 976')])})
P('Box wrench 36 mm',[('ill58','111 012 231')],{'111 012 231':V(None,[C('Tool kit','no longer has it',None,'G 5','4 Aug 55','20-137 976')])})
P('Socket wrench 13 mm',[('ill58','111 012 235 B')],{'111 012 235 B':S(C('Size','13 mm','14 mm','G 205'),since=('5 Jan 66','216 083 934'))})
P('Hub cap removal tool',[('ill58','311 012 243')],{'311 012 243':V(None,[C('Tool kit','has one',None,'G 7','2 Jan 59','422 999'),C('Shape','changed',None,'G 204','21 Jan 66','216 094 055')])})
P('Starting handle',[('ill58','211 012 301 A')],{'211 012 301 A':V(None,[C('Tool kit','no longer has it',None,'G 6','29 Aug 58','384 875')])})
f='/home/claude/oacdp/data/parts/history/changes.yml'; M='\n# === body, frame and general'
s=open(f).read().split(M)[0].rstrip()
open(f,'w').write(s+'\n'+M+' (read 31 Dec 2026: every A, R and G page) ===\n'+'\n\n'.join(OUT)+'\n'); print(len(OUT),sum(o.count('- {what') for o in OUT))
