// run a workflow script with stubbed hooks and print the first prompts
const fs=require('fs');
const [,, file, argsJson]=process.argv;
let s=fs.readFileSync(file,'utf8').replace('export const meta','const meta');
const prompts=[];
const agent=async(p,o)=>{prompts.push([o.label,o.phase,p]);return {landed:true,summary:'x',checks:[],open_issues:[]}};
const pipeline=async(items,...st)=>Promise.all(items.map(async(it,i)=>{let r=it;for(const f of st)r=await f(r,it,i);return r}));
const parallel=async(t)=>Promise.all(t.map(f=>f()));
new Function('agent','pipeline','parallel','log','phase','args','return (async()=>{'+s+'})()')(agent,pipeline,parallel,console.log,()=>{},JSON.parse(argsJson)).then(r=>{
  for(const [l,ph,p] of prompts){console.log('=====',l,ph,p.length);} 
  console.log(prompts[0][2]); if(/undefined|\[object/.test(prompts.map(x=>x[2]).join(' ')))console.log('!!! undefined in a prompt');
});
