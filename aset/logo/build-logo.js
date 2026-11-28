const {chromium}=require('playwright');const fs=require('fs');
const F='font-family="Inter Display, Inter, sans-serif" font-weight="900"';
// pin peta: lingkaran + ujung lancip, titik tengah (cx,cy), lebar w
const pin=(cx,cy,w,fill,hole)=>{const r=w/2,h=w*1.35;return `<path d="M${cx} ${cy+h-r} C ${cx-r*0.55} ${cy+r*0.9}, ${cx-r} ${cy+r*0.35}, ${cx-r} ${cy} A ${r} ${r} 0 1 1 ${cx+r} ${cy} C ${cx+r} ${cy+r*0.35}, ${cx+r*0.55} ${cy+r*0.9}, ${cx} ${cy+h-r} Z" fill="${fill}"/>`+(hole?`<circle cx="${cx}" cy="${cy}" r="${r*0.38}" fill="${hole}"/>`:'');};
const V={
 // B1: titik "j" jadi pin lokasi kuning
 'b1-pin-j':`<g id="m">
   <text x="0" y="0" ${F} font-size="250" letter-spacing="-5" fill="#fff">ȷabar</text>
   ${pin(35,-228,90,'#FFC72C','#0B1F3A')}
   <text x="0" y="225" ${F} font-size="250" letter-spacing="-5" fill="#FFC72C">tren<tspan fill="#fff">.</tspan></text></g>`,
 // B2: B1 + garis aksen kuning di kiri atas seperti template slide
 'b2-pin-aksen':`<g id="m"><rect x="8" y="-330" width="110" height="26" rx="4" fill="#FFC72C" opacity="0"/>
   <text x="0" y="0" ${F} font-size="250" letter-spacing="-5" fill="#fff">ȷabar</text>
   ${pin(35,-228,90,'#FFC72C','#0B1F3A')}
   <text x="0" y="225" ${F} font-size="250" letter-spacing="-5" fill="#FFC72C">tren<tspan fill="#fff">.</tspan></text>
   <rect x="8" y="285" width="160" height="26" rx="4" fill="#fff"/></g>`,
 // B3: lencana kotak membulat
 'b3-lencana':`<g id="m"><rect x="-80" y="-340" width="0" height="0"/>
   <rect id="box" x="-75" y="-345" width="712" height="690" rx="96" fill="none" stroke="#FFC72C" stroke-width="22"/>
   <text x="0" y="0" ${F} font-size="230" letter-spacing="-5" fill="#fff">ȷabar</text>
   ${pin(32,-212,82,'#FFC72C','#0B1F3A')}
   <text x="0" y="210" ${F} font-size="230" letter-spacing="-5" fill="#FFC72C">tren<tspan fill="#fff">.</tspan></text></g>`,
};
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1080}});
for(const [n,g] of Object.entries(V)){
  await p.setContent(`<html><body style="margin:0"><svg id="s" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1080" width="1080" height="1080"><rect width="1080" height="1080" fill="#0B1F3A"/>${g}</svg></body></html>`);
  await p.waitForTimeout(300);
  await p.evaluate(()=>{const m=document.getElementById('m');const bb=m.getBBox();
    const s=Math.min(1, 700/Math.max(bb.width,bb.height));
    m.setAttribute('transform',`translate(${540-(bb.x+bb.width/2)*s} ${540-(bb.y+bb.height/2)*s}) scale(${s})`);});
  await p.screenshot({path:n+'.png'});
  fs.writeFileSync(n+'.svg',await p.evaluate(()=>document.getElementById('s').outerHTML));
}
await b.close()})();
