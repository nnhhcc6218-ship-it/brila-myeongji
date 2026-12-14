const {chromium}=require('playwright');
(async()=>{const [file,sel,outdir,w,dsf]=process.argv.slice(2);
const b=await chromium.launch();const p=await b.newPage({viewport:{width:+w,height:1200},deviceScaleFactor:+(dsf||1)});
const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('requestfailed',r=>errs.push('fail '+r.url()));
await p.goto('file://'+file,{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(500);
const els=await p.$$(sel);
for(const el of els){const id=await el.getAttribute('id');await el.screenshot({path:`${outdir}/${id}.png`});}
console.log('rendered',els.length,'errors',errs);await b.close();})();
