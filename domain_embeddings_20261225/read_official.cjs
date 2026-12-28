const {chromium}=require('playwright');
const fs = require('fs');
const folder='/private/tmp/paper_domain_yz_20261225/';
const pages=[
['32','https://academic.oup.com/nar/advance-article/doi/10.1093/nar/gkag1208/9036064'],
['04','https://europepmc.org/article/PPR/PPR1279196'],
['04bio','https://www.biorxiv.org/content/10.64898/2026.07.09.737428v1'],
['04oup','https://academic.oup.com/bioinformatics/advance-article/doi/10.1093/bioinformatics/btag948/9258625']
];
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true,chromiumSandbox:true});
 const context=await browser.newContext({acceptDownloads:true});
 async function get([key,url]){
  const page=await context.newPage();
  try{
   const resp=await page.goto(url,{waitUntil:'domcontentloaded',timeout:26000});
   await page.waitForTimeout(4500);
   const title=await page.title();console.log(key,resp.status(),title.slice(0,120));
   if(resp.status()!=200||/just a moment|verification|captcha/i.test(title)){return}
   const links=await page.getByRole('link',{name:/PDF|full text/i}).all();
   for(const a of links){
     let href = await a.getAttribute('href');
     if (!href || !/\.pdf|pdf=render/i.test(href))continue;
     const src = new URL(href,page.url());
     if(!['academic.oup.com','www.biorxiv.org','europepmc.org'].includes(src.hostname))continue;
     const res=await context.request.get(src.href,{timeout:30000});
     const b=await res.body();
     console.log('PDF',key,res.status(),b.length,b.subarray(0,5).toString());
     if(b.subarray(0,5).toString()==='%PDF-'){
      fs.writeFileSync(folder+'article'+key+'.pdf',b);
      fs.writeFileSync(folder+'article'+key+'.url',src.href);break;
     }
   }
  }catch(e){console.log(key,e.message.slice(0,145))}
  finally{await page.close()}
 }
 await Promise.all(pages.map(get));await browser.close();
})()
