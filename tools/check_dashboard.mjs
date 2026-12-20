import fs from 'node:fs';
import vm from 'node:vm';
import assert from 'node:assert/strict';
import {fileURLToPath} from "node:url";
const root=fileURLToPath(new URL("..",import.meta.url));
const html=fs.readFileSync(root+'/Dashboard.html','utf8');
const code=html.split('<script>')[1].split('</script>')[0],els={};
const document={getElementById:id=>els[id]??(els[id]={value:({scenario:'Base',fy:'FY2026',dept:'All'})[id]})};
vm.runInNewContext(code,{document});

let rows=fs.readFileSync(root+'/validation/departments.csv','utf8').trim().split('\n').slice(1).map(r=>r.split(','));
let out=0;
for(let fy of ['FY2026','FY2025','FY2024']){
 for(let d of ['All','Transformers','Switchgear','Panels','Services']){
  els.fy.value=fy;els.dept.value=d;els.fy.onchange();
  let gap=rows.filter(r=>r[0]===fy&&(d==='All'||r[1]===d)).reduce((a,r)=>a+Number(r[8]),0);
  assert(els.bridgeTotal.innerHTML.includes((gap>=0?'+':'−')+(Math.abs(gap)/1e5).toFixed(2)));
  for(let m of ['Expenses','EBITDA','Revenue']){
   els.switch.onclick({target:{dataset:{m}}});assert(!els.graph.innerHTML.includes('NaN'));assert.equal(els.graph.innerHTML.split('<circle').length,13);out++
  }
 }
}
els.body.onclick({target:{dataset:{d:'All'}}});assert.equal(els.dept.value,'All');
for(let [s,amt] of [['Downside','6.52'],['Base','10.32'],['Upside','12.15']]){
 els.scenario.value=s;els.scenario.onchange();assert(els.outlook.innerHTML.includes(amt))
}
console.log('Validated '+out+' filter/trend combinations and three forecast cases in JS.')
