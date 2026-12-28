const {chromium}=require('playwright'),fs=require('fs');
(async()=>{
const br=await chromium.launch({channel:'chrome',headless:true,chromiumSandbox:true});
try{for(let id of [4,32]){
 const page=await br.newPage();
 await page.route('**/*',r=>r.abort());
 const path='/private/tmp/paper_domain_yz_20261225/read'+id;
 await page.setContent(fs.readFileSync(path+'.html','utf8'), {waitUntil:'load'});
 console.log(id,await page.evaluate(()=>({width:document.body.clientWidth,actual:document.body.scrollWidth,imgs:[...document.images].map(i=>[i.naturalWidth,i.naturalHeight]),tables:document.querySelectorAll('table').length,refs:document.querySelector('.refrow,.ref-content')?.innerText.slice(0,180),n:document.body.innerText.length, math:document.querySelectorAll('math').length, leftover:document.body.innerText.match(/(Open in new tab|Google Scholar|Download slide)/g)?.length})));
 await page.pdf({path:path+'.pdf',format:'A4',printBackground:true,tagged:true,outline:true,displayHeaderFooter:true,headerTemplate:'<span></span>',footerTemplate:'<div style="margin:0 17mm;width:100%;font-size:8pt;font-family:Arial;color:#5a6a74;display:flex;justify-content:space-between"><span>'+(id===4?'Wei et al.  ·  bioRxiv  ·  10.64898/2026.07.09.737428':'Edmunds et al.  ·  Nucleic Acids Research  ·  10.1093/nar/gkag1208')+'  ·  Offline edition</span><div><span class="pageNumber"></span> / <span class="totalPages"></span></div></div>',margin:{top:'16mm',bottom:'20mm',left:'17mm',right:'17mm'}});
 await page.close();
}}finally{await br.close()}
})()
