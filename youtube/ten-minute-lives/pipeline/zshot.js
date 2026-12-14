const {chromium}=require('playwright');
(async()=>{const [file,outdir]=process.argv.slice(2);
const b=await chromium.launch();const p=await b.newPage({viewport:{width:1920,height:1080}});
await p.goto('file://'+file,{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);
for(const el of await p.$$('.f')){await el.screenshot({path:`${outdir}/${await el.getAttribute('id')}.png`,omitBackground:true});}
console.log('ok');await b.close();})();
