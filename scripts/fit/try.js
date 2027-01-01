require('/home/claude/oacdp/src/assets/plate.js');const F=require('/home/claude/oacdp/src/assets/fit.js');
const R=require('/home/claude/work/rows.json');const by={};R.forEach(r=>(by[r._p]=by[r._p]||[]).push(r));
const B={my63:"08 04\n378 081 082 139\nUT 251 MGR PW\n1096200",my59:"06 11 9\n372 D23 139 166 181 544\nFR 231 SK 693 532400",dc63:"02 5\n428 207\nUF 2653 WHITE 1108500",k62:"24 04 2\n374 E33 025 139 168 181\nUT 231 SK1049 935900",k63:"23 02 3\n374 G22 025 139 168\nUT 231 BLAU 1077400",m216_64:"24 4\n367 056 139 216\n2313 523622 1290400",oct63:"22 O\n425 025 114\nUN 2413 454475 1188000",s64:"07 9\n429 081 114 119 798\nUX 2852 454483 5022300",r65:"10 5\n430 025 050 119 543\n2252 121783 5154700",arg:"08 6\n121 156 168 175\n010 056 075 081 106 113\nAR 2412 381783 5162500",v12:"20 4\n620 621\n374 025 056 119 181 191\n2312 523643 5139800",dc65:"03 N\n428 002 043 156\nUS 2652 131383 6053300",k67:"01 8\n156 175 240\n363 B42 024 056 080 108\nPA 2312 523538 7003400"};
const buses={};for(const k in B)buses[k]=F.bus({plate:B[k]});
buses.f1500=F.bus({plate:"12 03 3\n424 139\nUT 231 BLAU 1080000"});buses.only=F.bus({chassis:"1 096 200"});buses.barn=F.bus({chassis:"20-050 000",model:"221"});
const show=(p,pn,d)=>{for(const k in buses){const i=by[p].findIndex(r=>r.pn===pn);const a=F.row(by[p],i,buses[k]);console.log(' ',k.padEnd(8),a.cls,a.msg,'|',a.why,a.ask?'[ask]':'')}};
for(const pn of['211 609 139 A','211 609 139 B']){console.log(pn);show('ill32.html',pn)}
const T={};for(const k in buses){const c={};for(const p in by)by[p].forEach((r,i)=>{const a=F.row(by[p],i,buses[k]);c[a.cls+(r.types?'B':'')]=(c[a.cls+(r.types?'B':'')]||0)+1});console.log(k,JSON.stringify(c))}
module.exports={F,by,buses};
