// Cover highlight gaya logo B3: bingkai kuning membulat, pin lokasi, dua kata (putih + kuning).
const {chromium}=require('playwright');
const F='font-family="Inter Display, Inter, sans-serif" font-weight="900"';
const pin=(cx,cy,w,fill,hole)=>{const r=w/2,h=w*1.35;return `<path d="M${cx} ${cy+h-r} C ${cx-r*0.55} ${cy+r*0.9}, ${cx-r} ${cy+r*0.35}, ${cx-r} ${cy} A ${r} ${r} 0 1 1 ${cx+r} ${cy} C ${cx+r} ${cy+r*0.35}, ${cx+r*0.55} ${cy+r*0.9}, ${cx} ${cy+h-r} Z" fill="${fill}"/>`+(hole?`<circle cx="${cx}" cy="${cy}" r="${r*0.38}" fill="${hole}"/>`:'');};
const items=[['fakta-jabar','fakta','jabar'],['info-terkini','info','terkini'],['kirim-info','kirim','info'],['kerjasama','kerja','sama']];
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
for(const [file,a,c] of items){
  await p.setContent(`<html><body style="margin:0"><svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">
    <rect width="1080" height="1920" fill="#0B1F3A"/>
    <g id="t"><text x="0" y="0" ${F} font-size="190" letter-spacing="-4" fill="#fff">${a}</text>
    <text x="0" y="185" ${F} font-size="190" letter-spacing="-4" fill="#FFC72C">${c}<tspan fill="#fff">.</tspan></text></g>
    <g id="frame"></g></svg></body></html>`);
  await p.waitForTimeout(250);
  await p.evaluate((pinSrc)=>{
    const t=document.getElementById('t');const bb=t.getBBox();
    // skala supaya teks muat di lingkaran highlight (diameter efektif ±760px)
    const s=Math.min(0.62,330/bb.width);
    const W=bb.width*s, H=bb.height*s;
    const padX=62, padTop=125, padBot=62;
    const bw=W+2*padX, bh=H+padTop+padBot;
    const x0=540-bw/2, y0=960-bh/2;
    t.setAttribute('transform',`translate(${x0+padX-bb.x*s} ${y0+padTop-bb.y*s}) scale(${s})`);
    const f=document.getElementById('frame');
    f.innerHTML=`<rect x="${x0}" y="${y0}" width="${bw}" height="${bh}" rx="64" fill="none" stroke="#FFC72C" stroke-width="16"/>`+
      eval('('+pinSrc+')')(x0+padX+20, y0+58, 54, '#FFC72C', '#0B1F3A');
  }, pin.toString());
  await p.screenshot({path:file+'.jpg',type:'jpeg',quality:92});
}
await b.close()})();
