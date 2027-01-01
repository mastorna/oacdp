const log=console.log;console.log=()=>{};const {F,by,buses}=require('/home/claude/work/try.js');console.log=log;
function old(r,c){ if(r.types)return null; if(r.unparsed)return 'info'; const b=r.ranges.filter(x=>x.f!==null||x.t!==null); if(!b.length)return r.engine?'info':'yes'; return b.some(x=>(x.f===null||c>=x.f)&&(x.t===null||c<=x.t))?'yes':'no'}
const raw={my63:1096200,my59:532400,m216_64:1290400};
const which=process.argv[2],mode=process.argv[3];
const m={};
for(const p in by)by[p].forEach((r,i)=>{if(r.types)return;const a=F.row(by[p],i,buses[which]);
 let k; if(mode==='why'){if(a.cls!=='dep')return;k=a.msg+' | '+a.why.replace(/\d{3} \d{3} \d{3}( [A-Z]+)?/g,'PN')}
 else if(mode==='tm'){k=JSON.stringify(r.tm)+' => '+a.cls+(a.why.includes('chassis number is outside')?' (chassis)':'')+' | '+a.why}
 else {const o=old(r,raw[which]);if(o===a.cls||o==='info'||a.cls==='dep')return;k=o+'->'+a.cls+' | '+a.why}
 (m[k]=m[k]||[]).push(p+' '+r.pn+' '+(r.d||'').slice(0,40)+' TM '+JSON.stringify(r.tm)+' A '+JSON.stringify((r.a||'').slice(0,110)))});
Object.entries(m).sort((a,b)=>b[1].length-a[1].length).forEach(([k,v])=>log(v.length,k.slice(0,230),mode==='tm'?'':'\n      '+v[Math.floor(v.length/2)]))
