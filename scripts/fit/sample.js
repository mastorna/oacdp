const log=console.log;console.log=()=>{};const {F,by,buses}=require('/home/claude/work/try.js');console.log=log;
let s=777;const rnd=()=>(s=(s*1103515245+12345)%2147483648)/2147483648;
const L=[];for(const p in by)by[p].forEach((r,i)=>{if(!r.types&&(r.tm||/Chassis/.test(r.a||'')))L.push([p,i,r])});
const B=['my63','my59','dc63','m216_64','s64','v12','dc65','k67'];
for(let k=0;k<60;k++){const [p,i,r]=L[Math.floor(rnd()*L.length)],b=B[k%8],a=F.row(by[p],i,buses[b]);log(b.padEnd(7),buses[b].model,buses[b].order,'|',r.pn,(r.d||'').slice(0,34),'| TM',JSON.stringify(r.tm),'| A',JSON.stringify((r.a||'').slice(0,90)),'=>',a.cls,'|',a.why.slice(0,110))}
