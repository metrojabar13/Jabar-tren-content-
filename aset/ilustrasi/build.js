// Ilustrasi flat untuk konten @jabar_tren. Kanvas 900x560, latar transparan.
const {chromium}=require('playwright');const fs=require('fs');
const C={navy2:'#142E54',line:'#23406B',white:'#F4F6FA',shade:'#D9DFEA',y:'#FFC72C',y2:'#F2A81D',
 red:'#E2483A',red2:'#B8352A',leaf:'#3FA34D',leaf2:'#2D7A39',brown:'#C9762B',brown2:'#9E5419',
 noodle:'#F3C66B',broth:'#D98B3A',green:'#9CCB5A',choc:'#5B3A29',rice:'#FFFFFF'};
const shadow=(cx,cy,rx,ry=18)=>`<ellipse cx="${cx}" cy="${cy}" rx="${rx}" ry="${ry}" fill="#000" opacity=".22"/>`;
const steam=(x,y)=>[0,40,80].map(d=>`<path d="M${x+d} ${y} q-18 -30 0 -60 q18 -30 0 -60" fill="none" stroke="${C.white}" stroke-width="10" stroke-linecap="round" opacity=".55"/>`).join('');
const plate=(cx,cy,r)=>`${shadow(cx,cy+r*0.34,r*1.02,r*0.16)}<ellipse cx="${cx}" cy="${cy}" rx="${r}" ry="${r*0.34}" fill="${C.shade}"/><ellipse cx="${cx}" cy="${cy-6}" rx="${r*0.92}" ry="${r*0.3}" fill="${C.white}"/><ellipse cx="${cx}" cy="${cy-6}" rx="${r*0.62}" ry="${r*0.19}" fill="none" stroke="${C.shade}" stroke-width="4"/>`;
const rice=(cx,cy,w)=>`<path d="M${cx-w/2} ${cy} q${w/2} ${-w*0.95} ${w} 0 z" fill="${C.rice}" stroke="${C.shade}" stroke-width="4"/>`+
  [[-.2,-.25],[.05,-.45],[.22,-.2],[-.05,-.12]].map(([a,b])=>`<ellipse cx="${cx+a*w}" cy="${cy+b*w}" rx="7" ry="4" fill="${C.shade}"/>`).join('');
const drum=(x,y,s,rot)=>`<g transform="translate(${x} ${y}) rotate(${rot}) scale(${s})">
  <rect x="58" y="-9" width="70" height="18" rx="9" fill="${C.white}"/><circle cx="132" cy="-11" r="13" fill="${C.white}"/><circle cx="132" cy="11" r="13" fill="${C.white}"/>
  <path d="M-70 0 C-70 -58 30 -62 66 -14 L66 14 C30 62 -70 58 -70 0 Z" fill="${C.brown}"/>
  <path d="M-52 -8 C-40 -40 10 -44 40 -18" fill="none" stroke="${C.y2}" stroke-width="10" stroke-linecap="round" opacity=".8"/>
  ${[[-30,10],[0,22],[20,-4],[-45,-20]].map(([a,b])=>`<circle cx="${a}" cy="${b}" r="6" fill="${C.brown2}"/>`).join('')}</g>`;
const cobek=(cx,cy)=>`${shadow(cx,cy+46,120,16)}<path d="M${cx-120} ${cy} h240 q-10 52 -120 52 q-110 0 -120 -52z" fill="#6B6F7A"/><ellipse cx="${cx}" cy="${cy}" rx="120" ry="26" fill="#858A96"/><ellipse cx="${cx}" cy="${cy}" rx="98" ry="18" fill="${C.red}"/>
  ${[[-40,-4],[10,4],[50,-3],[-10,-8]].map(([a,b])=>`<circle cx="${cx+a}" cy="${cy+b}" r="7" fill="${C.red2}"/>`).join('')}<circle cx="${cx+30}" cy="${cy-2}" r="5" fill="${C.y}"/>
  <rect x="${cx+40}" y="${cy-110}" width="34" height="120" rx="17" transform="rotate(30 ${cx+57} ${cy-50})" fill="#9CA1AC"/>`;
const pepes=(cx,cy)=>`${shadow(cx,cy+40,170,18)}<path d="M${cx-180} ${cy+20} L${cx+180} ${cy+20} L${cx+150} ${cy-40} L${cx-150} ${cy-40}Z" fill="${C.leaf2}"/>
  <path d="M${cx-150} ${cy-40} C${cx-60} ${cy-110} ${cx+60} ${cy-110} ${cx+150} ${cy-40}Z" fill="${C.leaf}"/>
  <path d="M${cx-130} ${cy-40} C${cx-50} ${cy-92} ${cx+50} ${cy-92} ${cx+130} ${cy-40}" fill="none" stroke="#6CC377" stroke-width="5"/>
  <rect x="${cx-8}" y="${cy-104}" width="16" height="130" fill="#B9874E"/><rect x="${cx-150}" y="${cy-14}" width="300" height="10" fill="#2A6B33" opacity=".5"/>`;
const bowl=(cx,cy,r,fill,top)=>`${shadow(cx,cy+r*0.78,r*0.9,r*0.12)}<path d="M${cx-r} ${cy} A ${r} ${r*0.85} 0 0 0 ${cx+r} ${cy} Z" fill="${C.white}"/>
  <path d="M${cx-r*0.86} ${cy+r*0.38} A ${r} ${r*0.8} 0 0 0 ${cx+r*0.86} ${cy+r*0.38}" fill="none" stroke="${C.y}" stroke-width="14"/>
  <ellipse cx="${cx}" cy="${cy}" rx="${r}" ry="${r*0.24}" fill="${C.shade}"/><ellipse cx="${cx}" cy="${cy+2}" rx="${r*0.9}" ry="${r*0.19}" fill="${fill}"/>${top||''}`;
const cup=(cx,cy,s,fill)=>`<g transform="translate(${cx} ${cy}) scale(${s})">${shadow(0,118,150,16)}
  <ellipse cx="0" cy="112" rx="150" ry="22" fill="${C.shade}"/>
  <path d="M-110 -10 L110 -10 L92 100 Q0 128 -92 100 Z" fill="${C.white}"/>
  <path d="M104 10 C170 10 170 80 92 80" fill="none" stroke="${C.white}" stroke-width="20"/>
  <ellipse cx="0" cy="-10" rx="110" ry="24" fill="${fill||'#7B4A2C'}"/>
  <path d="M-30 -14 q30 -18 60 0 q-30 14 -60 0z" fill="#E9D3B5" opacity=".9"/>
  <rect x="-110" y="40" width="210" height="16" fill="${C.y}"/></g>`;
const S={
 hook:`${plate(450,430,250)}${rice(380,420,170)}${drum(560,385,0.85,-12)}
   <ellipse cx="470" cy="440" rx="40" ry="14" fill="${C.leaf}"/><circle cx="300" cy="438" r="22" fill="${C.red}"/>
   ${steam(330,250)}
   <g transform="translate(760 150)"><circle r="92" fill="${C.y}"/><circle r="74" fill="${C.white}"/><rect x="-5" y="-56" width="10" height="60" rx="5" fill="#0B1F3A"/><rect x="-4" y="-4" width="48" height="10" rx="5" fill="#0B1F3A" transform="rotate(30)"/><circle r="10" fill="${C.red}"/></g>
   <g transform="translate(110 280)"><rect x="-10" y="-150" width="20" height="230" rx="10" fill="${C.white}"/><rect x="-26" y="-170" width="52" height="70" rx="20" fill="${C.white}"/></g>
   <g transform="translate(160 280)"><rect x="-9" y="-160" width="18" height="240" rx="9" fill="${C.white}"/>${[-18,-6,6,18].map(d=>`<rect x="${d-3}" y="-200" width="6" height="60" rx="3" fill="${C.white}"/>`).join('')}</g>`,
 sunda:`${pepes(330,380)}${cobek(680,400)}${steam(270,250)}
   <g transform="translate(470 470)">${plate(0,0,110)}${rice(0,-10,90)}</g>`,
 prasmanan:`<rect x="70" y="330" width="760" height="160" rx="22" fill="${C.navy2}" stroke="${C.line}" stroke-width="6"/>${shadow(450,500,390,18)}
   ${bowl(180,350,95,C.leaf,'')}${bowl(390,340,95,C.brown,`${drum(390,322,0.42,-10)}`)}${bowl(600,350,95,'#E8D9A0',`<circle cx="575" cy="345" r="12" fill="${C.red}"/><circle cx="620" cy="350" r="10" fill="${C.leaf}"/>`)}
   ${bowl(770,370,70,C.red,'')}${steam(360,250)}
   <g transform="translate(130 150)"><rect x="-8" y="0" width="16" height="140" rx="8" fill="${C.white}" transform="rotate(-25)"/><ellipse cx="-30" cy="-20" rx="34" ry="44" fill="${C.white}" transform="rotate(-25)"/></g>
`,
 ayam:`${plate(450,430,270)}${drum(360,385,1.15,-18)}${drum(560,400,1.05,16)}
   <ellipse cx="300" cy="455" rx="60" ry="16" fill="${C.leaf}"/><circle cx="640" cy="458" r="30" fill="${C.red}"/><circle cx="632" cy="452" r="8" fill="${C.red2}"/>${steam(400,230)}
`,
 mie:`${bowl(360,330,210,C.broth,`
     ${[0,1,2,3,4,5].map(i=>`<path d="M${230+i*42} 330 q20 -26 40 0 t40 0" fill="none" stroke="${C.noodle}" stroke-width="12" stroke-linecap="round"/>`).join('')}
     <circle cx="300" cy="318" r="30" fill="#A9886A"/><circle cx="420" cy="322" r="30" fill="#A9886A"/><circle cx="292" cy="310" r="8" fill="#C7A585"/>
     <ellipse cx="360" cy="330" rx="34" ry="12" fill="${C.leaf}"/>`)}
   <rect x="430" y="90" width="16" height="300" rx="8" fill="${C.y}" transform="rotate(28 438 240)"/><rect x="470" y="90" width="16" height="300" rx="8" fill="${C.y2}" transform="rotate(32 478 240)"/>
   ${steam(320,160)}
   <g transform="translate(720 210)">${shadow(0,250,90,14)}<path d="M-80 0 L80 0 L62 240 L-62 240Z" fill="${C.white}" opacity=".35"/><path d="M-74 40 L74 40 L62 236 L-62 236Z" fill="${C.green}"/>
     <path d="M-74 40 C-40 70 -20 30 0 60 C20 90 40 40 74 60" fill="none" stroke="${C.choc}" stroke-width="12" stroke-linecap="round"/>
     <path d="M-60 120 C-20 150 20 110 60 140" fill="none" stroke="${C.choc}" stroke-width="10" stroke-linecap="round"/>
     <rect x="20" y="-90" width="14" height="190" rx="7" fill="${C.red}" transform="rotate(14 27 0)"/></g>`,
 kopi:`<circle cx="690" cy="170" r="90" fill="${C.y}" opacity=".9"/>
   <path d="M0 470 Q180 300 380 420 T760 360 L900 400 L900 560 L0 560Z" fill="${C.navy2}"/>
   <path d="M0 520 Q220 400 460 480 T900 460 L900 560 L0 560Z" fill="#1C3A66"/>
   ${cup(380,330,1.25)}${steam(330,150)}`,
 'kopi-gunung':`<path d="M0 430 L170 250 L280 360 L430 180 L620 400 L740 290 L900 430 L900 560 L0 560Z" fill="#1C3A66"/>
   ${[[90,470],[200,500],[760,480],[840,500]].map(([x,y])=>`<path d="M${x} ${y} l-34 60 h68z" fill="${C.leaf2}"/><path d="M${x} ${y-36} l-28 50 h56z" fill="${C.leaf}"/>`).join('')}
   ${cup(470,380,1.0)}${steam(430,220)}`,
 'kopi-hujan':`<rect x="120" y="40" width="660" height="400" rx="24" fill="#1C3A66" stroke="${C.white}" stroke-width="16"/>
   <rect x="442" y="40" width="16" height="400" fill="${C.white}"/><rect x="120" y="232" width="660" height="16" fill="${C.white}"/>
   ${Array.from({length:22},(_,i)=>`<line x1="${150+(i*61)%600}" y1="${70+(i*47)%320}" x2="${140+(i*61)%600}" y2="${100+(i*47)%320}" stroke="#78BEFF" stroke-width="6" stroke-linecap="round"/>`).join('')}
   <rect x="60" y="430" width="780" height="30" rx="12" fill="${C.brown2}"/>
   ${cup(450,330,0.95)}${steam(410,170)}`,
 api:`<path d="M0 150 Q150 60 300 130 T600 110 T900 120 L900 0 L0 0Z" fill="#33557F" opacity=".45"/>
   ${[[30,330,200],[260,300,180],[470,340,200],[690,310,180]].map(([x,y,w])=>`
     <path d="M${x-20} ${y} L${x+w/2} ${y-110} L${x+w+20} ${y}Z" fill="#1C3A66"/>
     <rect x="${x}" y="${y}" width="${w}" height="${520-y}" fill="${C.navy2}" stroke="${C.line}" stroke-width="5"/>
     <rect x="${x+30}" y="${y+50}" width="50" height="60" fill="${C.y}"/><rect x="${x+w-80}" y="${y+50}" width="50" height="60" fill="${C.red}"/>`).join('')}
   ${[[130,250,1.3],[350,210,1.1],[570,250,1.35],[780,220,1.0],[240,320,0.7],[660,330,0.75]].map(([x,y,k])=>`<g transform="translate(${x} ${y}) scale(${k})">
     <path d="M0 -160 C-70 -90 -80 -20 -40 20 C-20 40 20 40 40 20 C80 -20 70 -90 0 -160Z" fill="${C.red}"/>
     <path d="M0 -100 C-40 -60 -45 -10 -20 12 C-8 22 8 22 20 12 C45 -10 40 -60 0 -100Z" fill="${C.y}"/></g>`).join('')}
   <rect x="0" y="520" width="900" height="40" fill="#1C3A66"/>`,
 monumen:`${shadow(450,520,220,16)}<rect x="300" y="460" width="300" height="60" rx="8" fill="${C.shade}"/><rect x="340" y="420" width="220" height="50" rx="8" fill="${C.white}"/>
   <path d="M450 40 C380 140 400 250 360 330 C340 380 380 420 450 420 C520 420 560 380 540 330 C500 250 520 140 450 40Z" fill="${C.white}"/>
   <path d="M450 150 C415 220 430 280 410 330 C400 360 420 392 450 392 C480 392 500 360 490 330 C470 280 485 220 450 150Z" fill="${C.y}"/>
   <path d="M450 260 C435 300 440 330 430 350 C425 365 435 380 450 380 C465 380 475 365 470 350 C460 330 465 300 450 260Z" fill="${C.red}"/>
   ${[0,1,2].map(i=>`<path d="M${180+i*20} ${420-i*60} q-30 -40 0 -80" fill="none" stroke="${C.white}" stroke-width="8" stroke-linecap="round" opacity=".35"/><path d="M${700-i*20} ${420-i*60} q30 -40 0 -80" fill="none" stroke="${C.white}" stroke-width="8" stroke-linecap="round" opacity=".35"/>`).join('')}`,
 parijs:`<g opacity=".55"><path d="M700 40 L740 40 L770 300 L820 520 L760 520 L735 380 L705 380 L680 520 L620 520 L670 300Z" fill="#33557F"/><rect x="650" y="290" width="140" height="18" fill="#33557F"/><rect x="630" y="370" width="180" height="16" fill="#33557F"/></g>
   ${shadow(380,525,320,16)}
   <rect x="80" y="210" width="600" height="310" fill="${C.white}"/>
   <rect x="60" y="190" width="640" height="34" fill="${C.shade}"/>
   <path d="M260 190 L260 110 L320 70 L440 70 L500 110 L500 190Z" fill="${C.white}"/><rect x="330" y="95" width="100" height="20" fill="${C.y}"/>
   ${[0,1,2,3,4].map(i=>`<rect x="${110+i*112}" y="250" width="60" height="110" rx="30" fill="#33557F"/><rect x="${110+i*112}" y="390" width="60" height="130" fill="${i===2?C.y:'#33557F'}"/>`).join('')}
   <rect x="80" y="232" width="600" height="8" fill="${C.y}"/>`,
 pasar:`${shadow(450,525,380,16)}${[0,1,2].map(i=>`<g transform="translate(${90+i*250} 0)">
     <rect x="0" y="260" width="220" height="260" fill="${C.navy2}" stroke="${C.line}" stroke-width="5"/>
     ${[0,1,2,3,4].map(j=>`<rect x="${j*44}" y="200" width="44" height="70" fill="${j%2?C.white:[C.red,C.y,C.leaf][i]}"/>`).join('')}
     <path d="M0 270 ${[0,1,2,3,4].map(j=>`q22 26 44 0`).join(' ')}" fill="${[C.red,C.y,C.leaf][i]}"/>
     <rect x="30" y="330" width="160" height="60" rx="8" fill="${C.shade}"/><rect x="50" y="300" width="40" height="36" rx="6" fill="${C.brown}"/><rect x="110" y="306" width="50" height="30" rx="6" fill="${C.y2}"/></g>`).join('')}
   <path d="M40 90 Q450 190 860 90" fill="none" stroke="${C.white}" stroke-width="4" opacity=".6"/>
   ${Array.from({length:13},(_,i)=>{const x=60+i*65;const y=90+100*Math.sin(Math.PI*(x-40)/820)*0.98;return `<circle cx="${x}" cy="${y}" r="12" fill="${C.y}"/>`}).join('')}`,
 'tas-oleh':`${shadow(450,520,260,16)}
   <path d="M260 220 L640 220 L680 520 L220 520Z" fill="${C.y}"/><path d="M260 220 L640 220 L650 280 L250 280Z" fill="${C.y2}"/>
   <path d="M340 220 C340 120 560 120 560 220" fill="none" stroke="${C.white}" stroke-width="22" stroke-linecap="round"/>
   <rect x="330" y="330" width="240" height="120" rx="20" fill="${C.white}"/>
   <text x="450" y="405" text-anchor="middle" font-family="Inter Display" font-weight="900" font-size="46" fill="#0B1F3A">BANDUNG</text>
   <g transform="translate(720 160)"><path d="M0 120 C-30 70 -70 40 -70 0 A70 70 0 1 1 70 0 C70 40 30 70 0 120Z" fill="${C.red}"/><circle r="28" fill="${C.white}"/></g>`,
 bolen:`${plate(450,440,300)}${[[300,380],[450,360],[600,380]].map(([x,y])=>`<g transform="translate(${x} ${y})">
     <rect x="-90" y="-45" width="180" height="90" rx="45" fill="#E7B566"/>
     ${[-50,-15,20,55].map(d=>`<path d="M${d} -42 q14 42 0 84" fill="none" stroke="#C98A3A" stroke-width="7"/>`).join('')}
     <ellipse cx="0" cy="-28" rx="60" ry="10" fill="#F6D9A3" opacity=".7"/></g>`).join('')}`,
 brownies:`${shadow(450,500,300,16)}<rect x="170" y="300" width="560" height="200" rx="16" fill="${C.white}"/>
   <rect x="200" y="260" width="500" height="170" rx="12" fill="#5B3A29"/><rect x="200" y="260" width="500" height="34" rx="12" fill="#3E2619"/>
   ${[0,1,2,3].map(i=>`<line x1="${325+i*125-125}" y1="270" x2="${325+i*125-125}" y2="430" stroke="#2E1B11" stroke-width="5"/>`).join('')}
   ${[[260,330],[420,370],[560,320],[640,390]].map(([x,y])=>`<rect x="${x}" y="${y}" width="22" height="22" rx="4" fill="${C.y}" transform="rotate(20 ${x} ${y})"/>`).join('')}
   <g transform="translate(740 210) rotate(12)"><rect x="-70" y="-50" width="140" height="100" rx="10" fill="#5B3A29"/><rect x="-70" y="-50" width="140" height="22" rx="8" fill="#3E2619"/></g>`,
 bolu:`${plate(450,450,280)}<path d="M240 420 L240 280 Q450 200 660 280 L660 420 Q450 470 240 420Z" fill="#F3D08A"/>
   <path d="M240 280 Q450 200 660 280 Q450 330 240 280Z" fill="#FBE7B8"/>
   <path d="M240 340 Q450 400 660 340" fill="none" stroke="${C.white}" stroke-width="16"/>
   <path d="M600 300 L660 280 L660 420 L600 430Z" fill="#E3B866" opacity=".6"/>${steam(380,170)}`,
 peuyeum:`<rect x="120" y="60" width="660" height="18" rx="9" fill="#9E5419"/>
   ${[0,1,2,3,4].map(i=>{const x=190+i*125;return `<line x1="${x}" y1="78" x2="${x}" y2="130" stroke="#C9A25A" stroke-width="6"/>
     ${[0,1,2].map(j=>`<ellipse cx="${x+(j-1)*28}" cy="${210+j*10}" rx="26" ry="85" fill="#F2E3B3" stroke="#D9C38A" stroke-width="4" transform="rotate(${(j-1)*8} ${x} 130)"/>`).join('')}`}).join('')}
   <rect x="80" y="440" width="740" height="70" rx="14" fill="${C.brown2}"/>${shadow(450,520,380,14)}`,
 'biji-kopi':`${shadow(450,520,300,16)}
   <path d="M200 520 Q210 330 330 260" fill="none" stroke="${C.leaf2}" stroke-width="16"/>
   ${[[300,300,-30],[230,400,20],[370,230,-60]].map(([x,y,r])=>`<ellipse cx="${x}" cy="${y}" rx="70" ry="34" fill="${C.leaf}" transform="rotate(${r} ${x} ${y})"/>`).join('')}
   ${[[330,330],[360,360],[310,370]].map(([x,y])=>`<circle cx="${x}" cy="${y}" r="20" fill="${C.red}"/>`).join('')}
   ${[[520,440,20],[610,470,-15],[700,430,35],[600,380,5],[690,500,60]].map(([x,y,r])=>`<g transform="translate(${x} ${y}) rotate(${r})"><ellipse rx="46" ry="34" fill="#6B3E22"/><path d="M-36 0 Q0 -18 36 0" fill="none" stroke="#3E2619" stroke-width="7"/></g>`).join('')}`,
 'es-kopi':`${shadow(450,520,200,14)}
   <path d="M330 140 L570 140 L540 510 L360 510Z" fill="${C.white}" opacity=".3"/>
   <path d="M342 240 L558 240 L540 506 L360 506Z" fill="#C89B6D"/>
   <path d="M347 300 L553 300 L540 506 L360 506Z" fill="#8A5A36"/>
   <path d="M352 380 L548 380 L540 506 L360 506Z" fill="#5B3A29"/>
   ${[[400,270],[480,320],[430,350]].map(([x,y])=>`<rect x="${x}" y="${y}" width="44" height="44" rx="8" fill="${C.white}" opacity=".7" transform="rotate(15 ${x} ${y})"/>`).join('')}
   <rect x="470" y="40" width="20" height="300" rx="10" fill="${C.y}" transform="rotate(12 480 190)"/>
   <rect x="320" y="128" width="260" height="22" rx="11" fill="${C.white}" opacity=".6"/>
   <g transform="translate(700 380)"><rect x="-70" y="-40" width="140" height="80" rx="16" fill="#9E5419"/><text y="12" text-anchor="middle" font-family="Inter Display" font-weight="900" font-size="30" fill="${C.white}">AREN</text></g>`,
 nobar:`${shadow(450,520,360,16)}
   <rect x="170" y="70" width="560" height="330" rx="24" fill="#1C3A66" stroke="${C.white}" stroke-width="14"/>
   <rect x="200" y="100" width="500" height="270" rx="10" fill="#2E8B57"/>
   <rect x="200" y="230" width="500" height="6" fill="${C.white}" opacity=".7"/><circle cx="450" cy="233" r="50" fill="none" stroke="${C.white}" stroke-width="6" opacity=".7"/>
   <g transform="translate(560 180)"><circle r="34" fill="${C.white}"/><path d="M0 -14 L13 -4 L8 12 L-8 12 L-13 -4Z" fill="#0B1F3A"/></g>
   <rect x="420" y="400" width="60" height="40" fill="${C.white}"/>
   ${[0,1,2,3,4,5,6].map(i=>{const x=120+i*110;return `<circle cx="${x}" cy="455" r="34" fill="${i%2?'#2F6FDE':'#1F57C3'}"/><path d="M${x-55} 540 Q${x} 470 ${x+55} 540Z" fill="${i%2?'#2F6FDE':'#1F57C3'}"/>`}).join('')}
   <path d="M60 470 L100 360" stroke="${C.white}" stroke-width="10" stroke-linecap="round"/><path d="M100 360 l60 -20 l-10 50 z" fill="#2F6FDE"/>
   <path d="M840 470 L800 360" stroke="${C.white}" stroke-width="10" stroke-linecap="round"/><path d="M800 360 l-60 -20 l10 50 z" fill="#2F6FDE"/>`,
 bioskop:`${shadow(450,520,360,16)}
   <rect x="120" y="60" width="660" height="300" rx="14" fill="${C.white}"/><rect x="140" y="80" width="620" height="260" rx="8" fill="#2E8B57"/>
   <rect x="140" y="205" width="620" height="6" fill="${C.white}" opacity=".7"/>
   <g transform="translate(450 208)"><circle r="40" fill="${C.white}"/><path d="M0 -16 L15 -5 L9 14 L-9 14 L-15 -5Z" fill="#0B1F3A"/></g>
   ${[0,1].map(r=>[0,1,2,3,4,5].map(c=>`<rect x="${150+c*105}" y="${400+r*70}" width="90" height="56" rx="14" fill="${C.red}"/><rect x="${160+c*105}" y="${380+r*70}" width="70" height="30" rx="10" fill="${C.red2}"/>`).join('')).join('')}`,
 'gunung-garut':`<path d="M0 420 L150 230 L260 330 L420 120 L600 360 L720 250 L900 420 L900 560 L0 560Z" fill="#33557F"/>
   <path d="M420 120 L470 185 L445 180 L420 200 L395 180 L370 185Z" fill="${C.white}" opacity=".0"/>
   <path d="M0 470 L200 360 L380 450 L560 330 L760 440 L900 380 L900 560 L0 560Z" fill="${C.leaf2}"/>
   <ellipse cx="450" cy="520" rx="260" ry="34" fill="#78BEFF" opacity=".8"/>
   ${[[120,470],[200,500],[700,480],[790,500],[640,520]].map(([x,y])=>`<path d="M${x} ${y} l-30 55 h60z" fill="${C.leaf}"/>`).join('')}
   <circle cx="740" cy="110" r="60" fill="${C.y}" opacity=".9"/>
   ${[0,1,2].map(i=>`<path d="M${150+i*80} ${120+i*14} q20 -16 40 0 q20 -16 40 0" fill="none" stroke="${C.white}" stroke-width="7" stroke-linecap="round" opacity=".7"/>`).join('')}`,
 dodol:`${plate(450,450,300)}
   ${[[300,380,-15],[400,360,8],[500,385,-5],[600,360,12],[350,420,5],[550,420,-10]].map(([x,y,r])=>`<g transform="translate(${x} ${y}) rotate(${r})">
     <path d="M-60 -18 L-90 -34 L-90 34 L-60 18Z" fill="${C.red}"/><path d="M60 -18 L90 -34 L90 34 L60 18Z" fill="${C.red}"/>
     <rect x="-62" y="-26" width="124" height="52" rx="14" fill="#E2483A"/><rect x="-40" y="-26" width="80" height="52" fill="${C.y}"/>
     <rect x="-26" y="-10" width="52" height="20" rx="6" fill="#5B3A29"/></g>`).join('')}`,
 'jaket-kulit':`${shadow(450,525,240,16)}
   <path d="M300 120 L380 90 L450 140 L520 90 L600 120 L700 260 L640 300 L610 250 L610 510 L290 510 L290 250 L260 300 L200 260Z" fill="#7A4A2A"/>
   <path d="M380 90 L450 140 L520 90 L500 200 L450 240 L400 200Z" fill="#5B3420"/>
   <rect x="444" y="240" width="12" height="270" fill="#C9A25A"/>
   <rect x="320" y="320" width="80" height="12" rx="6" fill="#5B3420"/><rect x="500" y="320" width="80" height="12" rx="6" fill="#5B3420"/>
   <g transform="translate(720 420)"><rect x="-60" y="-24" width="120" height="48" rx="10" fill="${C.y}"/><text y="10" text-anchor="middle" font-family="Inter Display" font-weight="900" font-size="26" fill="#0B1F3A">KULIT</text></g>`,
 termometer:`${shadow(450,525,260,16)}
   <rect x="400" y="60" width="100" height="380" rx="50" fill="${C.white}"/><circle cx="450" cy="450" r="80" fill="${C.white}"/>
   <rect x="425" y="160" width="50" height="300" rx="25" fill="${C.red}"/><circle cx="450" cy="450" r="58" fill="${C.red}"/>
   ${[0,1,2,3,4].map(i=>`<rect x="510" y="${110+i*60}" width="40" height="8" rx="4" fill="${C.white}" opacity=".7"/>`).join('')}
   <g transform="translate(230 170)"><circle r="70" fill="${C.y}"/>${[0,45,90,135,180,225,270,315].map(a=>`<rect x="-6" y="-112" width="12" height="28" rx="6" fill="${C.y}" transform="rotate(${a})"/>`).join('')}</g>
   <g transform="translate(680 220)"><ellipse rx="110" ry="55" fill="${C.shade}"/><ellipse cx="-60" cy="15" rx="60" ry="40" fill="${C.shade}"/><ellipse cx="55" cy="-25" rx="60" ry="45" fill="${C.white}"/>
     ${[-50,0,50].map(x=>`<line x1="${x}" y1="70" x2="${x-14}" y2="110" stroke="#78BEFF" stroke-width="8" stroke-linecap="round"/>`).join('')}</g>`,
 wisata:`<g transform="translate(450 0)">${shadow(0,515,300,18)}
   <rect x="-230" y="230" width="300" height="280" rx="34" fill="${C.y}"/><rect x="-230" y="230" width="300" height="60" rx="30" fill="${C.y2}"/>
   <rect x="-130" y="170" width="100" height="70" rx="20" fill="none" stroke="${C.white}" stroke-width="18"/>
   <rect x="-170" y="300" width="26" height="200" rx="8" fill="${C.y2}"/><rect x="-4" y="300" width="26" height="200" rx="8" fill="${C.y2}"/>
   <circle cx="-120" cy="400" r="34" fill="${C.white}"/><text x="-120" y="414" text-anchor="middle" font-family="Inter Display" font-weight="900" font-size="38" fill="#0B1F3A">BDG</text>
   <g transform="translate(150 300)"><rect x="-80" y="-60" width="200" height="140" rx="24" fill="${C.white}"/><rect x="-20" y="-90" width="70" height="40" rx="10" fill="${C.white}"/>
     <circle cx="20" cy="10" r="48" fill="#0B1F3A"/><circle cx="20" cy="10" r="30" fill="#33557F"/><circle cx="8" cy="-2" r="9" fill="${C.white}" opacity=".7"/><circle cx="90" cy="-36" r="10" fill="${C.red}"/></g>
   <g transform="translate(220 90)"><path d="M0 120 C-30 70 -70 40 -70 0 A70 70 0 1 1 70 0 C70 40 30 70 0 120Z" fill="${C.red}"/><circle r="28" fill="${C.white}"/></g>
   <path d="M-260 140 q120 -90 240 -20 t220 -40" fill="none" stroke="${C.white}" stroke-width="8" stroke-dasharray="4 22" stroke-linecap="round" opacity=".6"/></g>`,
 kantor:`<g transform="translate(450 0)">${shadow(0,520,330,18)}
   <rect x="-260" y="180" width="200" height="330" rx="10" fill="${C.navy2}" stroke="${C.line}" stroke-width="6"/>
   <rect x="-40" y="80" width="230" height="430" rx="10" fill="${C.white}"/>
   <rect x="210" y="250" width="120" height="260" rx="10" fill="${C.navy2}" stroke="${C.line}" stroke-width="6"/>
   ${[0,1,2,3,4,5].map(r=>[0,1,2].map(c=>`<rect x="${-18+c*72}" y="${110+r*62}" width="46" height="36" rx="6" fill="${(r+c)%3?'#9FB3CF':C.y}"/>`).join('')).join('')}
   ${[0,1,2,3].map(r=>[0,1].map(c=>`<rect x="${-232+c*80}" y="${210+r*70}" width="50" height="40" rx="6" fill="#33557F"/>`).join('')).join('')}
   <rect x="45" y="440" width="60" height="70" rx="6" fill="#0B1F3A"/>
   <g transform="translate(300 120)"><path d="M0 120 C-30 70 -70 40 -70 0 A70 70 0 1 1 70 0 C70 40 30 70 0 120Z" fill="${C.y}"/><circle r="28" fill="#0B1F3A"/></g></g>`,

 angklung:`${shadow(450,525,260,16)}
   <rect x="250" y="500" width="400" height="22" rx="8" fill="#9E5419"/>
   <rect x="262" y="90" width="18" height="420" rx="6" fill="#C9762B"/><rect x="620" y="90" width="18" height="420" rx="6" fill="#C9762B"/>
   <rect x="250" y="90" width="400" height="20" rx="8" fill="#9E5419"/><rect x="250" y="300" width="400" height="16" rx="6" fill="#9E5419"/>
   ${[[330,130,370],[420,170,330],[510,210,290]].map(([x,t,h],i)=>`<rect x="${x-26}" y="${t}" width="52" height="${h}" rx="22" fill="${i%2?'#F3C66B':'#E7B656'}" stroke="#9E5419" stroke-width="5"/>
     <rect x="${x-14}" y="${t+h-120}" width="28" height="70" rx="10" fill="#9E5419" opacity=".55"/><rect x="${x-26}" y="${t+40}" width="52" height="10" fill="#C9762B"/>`).join('')}
   <g transform="translate(740 160)"><circle r="16" fill="${C.y}"/><rect x="12" y="-90" width="8" height="90" fill="${C.y}"/><path d="M20 -90 q40 10 30 50" fill="none" stroke="${C.y}" stroke-width="8"/></g>
   <g transform="translate(150 240)"><circle r="12" fill="${C.white}"/><rect x="8" y="-70" width="7" height="70" fill="${C.white}"/></g>`,
 wayang:`${shadow(450,525,200,16)}
   <rect x="442" y="330" width="16" height="200" rx="6" fill="#9E5419"/>
   <path d="M360 330 L540 330 L580 520 L320 520Z" fill="${C.red}"/><path d="M360 330 L540 330 L555 400 L345 400Z" fill="${C.y}"/>
   ${[370,410,450,490,530].map(x=>`<circle cx="${x}" cy="365" r="8" fill="${C.red2}"/>`).join('')}
   <rect x="425" y="270" width="50" height="70" rx="10" fill="#E8B07A"/>
   <ellipse cx="450" cy="210" rx="70" ry="82" fill="#E8B07A"/>
   <path d="M378 170 Q450 70 522 170 L522 140 Q450 40 378 140Z" fill="#0B1F3A"/>
   <path d="M395 120 L450 60 L505 120Z" fill="${C.y}"/><circle cx="450" cy="92" r="10" fill="${C.red}"/>
   <ellipse cx="425" cy="205" rx="10" ry="6" fill="#0B1F3A"/><ellipse cx="478" cy="205" rx="10" ry="6" fill="#0B1F3A"/>
   <path d="M450 210 q12 30 26 34" fill="none" stroke="#B07A4A" stroke-width="6"/><path d="M425 255 q25 14 50 0" fill="none" stroke="${C.red2}" stroke-width="7" stroke-linecap="round"/>
   <path d="M360 340 Q290 380 280 460" fill="none" stroke="#E8B07A" stroke-width="16" stroke-linecap="round"/><path d="M540 340 Q610 380 620 460" fill="none" stroke="#E8B07A" stroke-width="16" stroke-linecap="round"/>
   <line x1="280" y1="460" x2="240" y2="140" stroke="#9E5419" stroke-width="6"/><line x1="620" y1="460" x2="660" y2="140" stroke="#9E5419" stroke-width="6"/>`,
 sepatu:`${shadow(450,500,300,18)}
   <path d="M170 470 L170 300 Q170 260 210 260 L330 260 Q360 340 450 360 L640 400 Q720 420 730 470 Z" fill="#7A4A2A"/>
   <path d="M170 470 L730 470 L730 495 Q450 505 170 495Z" fill="#3A2416"/>
   <path d="M210 260 L330 260 Q345 300 370 320 L240 320Z" fill="#5B3420"/>
   ${[0,1,2,3].map(i=>`<line x1="${355+i*35}" y1="${320+i*12}" x2="${330+i*35}" y2="${360+i*12}" stroke="${C.white}" stroke-width="7" stroke-linecap="round"/>`).join('')}
   <path d="M200 420 L700 420" stroke="#C9A25A" stroke-width="5" stroke-dasharray="14 10"/>
   <g transform="translate(720 200)"><rect x="-80" y="-60" width="160" height="120" rx="16" fill="${C.y}"/><path d="M-40 -60 q40 -60 80 0" fill="none" stroke="${C.y2}" stroke-width="12"/><rect x="-20" y="-10" width="40" height="20" rx="6" fill="#0B1F3A"/></g>`,
 rajut:`${shadow(450,525,250,16)}
   <path d="M300 120 L380 95 Q450 140 520 95 L600 120 L720 290 L650 330 L600 260 L600 510 L300 510 L300 260 L250 330 L180 290Z" fill="${C.red}"/>
   <path d="M380 95 Q450 160 520 95 Q450 120 380 95Z" fill="${C.red2}"/>
   ${[0,1,2,3,4,5].map(r=>[0,1,2,3,4,5,6].map(c=>`<path d="M${318+c*40} ${280+r*36} l14 18 l14 -18" fill="none" stroke="${C.red2}" stroke-width="5"/>`).join('')).join('')}
   <rect x="300" y="200" width="300" height="40" fill="${C.y}"/>${[0,1,2,3,4,5,6].map(c=>`<rect x="${318+c*40}" y="212" width="16" height="16" fill="${C.white}" transform="rotate(45 ${326+c*40} 220)"/>`).join('')}
   <rect x="300" y="480" width="300" height="30" fill="${C.red2}"/>
   <g transform="translate(760 430)"><circle r="60" fill="${C.y}"/>${[-30,0,30].map(d=>`<path d="M-55 ${d} Q0 ${d-30} 55 ${d}" fill="none" stroke="${C.y2}" stroke-width="5"/>`).join('')}
     <line x1="-40" y1="-90" x2="10" y2="10" stroke="${C.white}" stroke-width="8" stroke-linecap="round"/><line x1="40" y1="-90" x2="-10" y2="10" stroke="${C.white}" stroke-width="8" stroke-linecap="round"/></g>`,
 jeans:`${shadow(450,530,230,16)}
   <path d="M310 90 L590 90 L620 520 L475 520 L450 250 L425 520 L280 520Z" fill="#3B6FB6"/>
   <rect x="305" y="90" width="290" height="40" fill="#2E5A96"/>
   ${[330,400,500,570].map(x=>`<rect x="${x-6}" y="84" width="12" height="52" rx="4" fill="#24497C"/>`).join('')}
   <circle cx="450" cy="110" r="10" fill="${C.y}"/><line x1="450" y1="130" x2="450" y2="240" stroke="${C.y}" stroke-width="5" stroke-dasharray="10 8"/>
   <path d="M330 140 q40 60 90 10" fill="none" stroke="${C.y}" stroke-width="5" stroke-dasharray="10 8"/><path d="M570 140 q-40 60 -90 10" fill="none" stroke="${C.y}" stroke-width="5" stroke-dasharray="10 8"/>
   <path d="M290 480 L440 480" stroke="${C.y}" stroke-width="5" stroke-dasharray="10 8"/><path d="M460 480 L612 480" stroke="${C.y}" stroke-width="5" stroke-dasharray="10 8"/>
   <g transform="translate(720 210)"><path d="M-70 -40 L40 -40 L80 0 L40 40 L-70 40Z" fill="${C.y}"/><circle cx="40" cy="0" r="10" fill="#0B1F3A"/><text x="-20" y="12" text-anchor="middle" font-family="Inter Display" font-weight="900" font-size="32" fill="#0B1F3A">BDG</text></g>`,

 cai:`${shadow(450,525,300,16)}
   <path d="M140 470 C260 420 330 520 450 470 S640 420 760 470 L760 520 L140 520Z" fill="#3B82C4"/>
   <path d="M140 490 C260 450 330 530 450 490 S640 450 760 490" fill="none" stroke="#9CD3FF" stroke-width="8" opacity=".7"/>
   <path d="M450 60 C450 60 330 220 330 300 A120 120 0 0 0 570 300 C570 220 450 60 450 60Z" fill="#5BB0F0"/>
   <path d="M400 290 A55 55 0 0 0 440 350" fill="none" stroke="${C.white}" stroke-width="14" stroke-linecap="round" opacity=".8"/>
   <g transform="translate(700 170)"><circle r="56" fill="${C.y}"/></g>
   <g transform="translate(190 250)"><path d="M0 -40 C0 -40 -28 0 -28 18 A28 28 0 0 0 28 18 C28 0 0 -40 0 -40Z" fill="#9CD3FF"/></g>`,
 pohon:`${shadow(450,525,260,16)}
   <rect x="420" y="300" width="60" height="220" rx="14" fill="#7A4A2A"/>
   <path d="M420 420 L360 470 M480 400 L540 450" stroke="#7A4A2A" stroke-width="20" stroke-linecap="round"/>
   <circle cx="450" cy="200" r="150" fill="${C.leaf}"/><circle cx="330" cy="260" r="100" fill="${C.leaf2}"/><circle cx="570" cy="260" r="100" fill="${C.leaf2}"/>
   ${[[400,170],[500,220],[360,280],[560,300],[450,300],[520,140]].map(([x,y])=>`<circle cx="${x}" cy="${y}" r="16" fill="${C.red}"/>`).join('')}
   <path d="M160 500 C260 470 330 530 420 505" fill="none" stroke="#5BB0F0" stroke-width="18" stroke-linecap="round"/>
   <path d="M480 505 C580 480 660 530 750 500" fill="none" stroke="#5BB0F0" stroke-width="18" stroke-linecap="round"/>`,
 'papan-ci':`${shadow(450,525,240,16)}
   <rect x="438" y="110" width="24" height="410" rx="8" fill="#9CA1AC"/>
   ${[['Cimahi',150,-1],['Cibeunying',250,1],['Cianjur',350,-1]].map(([t,y,d])=>`<g transform="translate(450 ${y})"><path d="${d>0?'M-20 -38 L260 -38 L300 0 L260 38 L-20 38Z':'M20 -38 L-260 -38 L-300 0 L-260 38 L20 38Z'}" fill="${d>0?C.y:C.white}"/>
     <text x="${d>0?120:-120}" y="14" text-anchor="middle" font-family="Inter Display" font-weight="900" font-size="40" fill="#0B1F3A">${t}</text></g>`).join('')}
   <path d="M120 500 C240 470 330 530 450 500 S660 470 780 500" fill="none" stroke="#5BB0F0" stroke-width="16" stroke-linecap="round"/>`,
 udang:`${shadow(450,520,280,16)}
   <g transform="translate(450 300)">
   <path d="M200 -40 C150 -150 -80 -170 -170 -60 C-220 0 -190 90 -120 120 L-60 60 C-110 40 -120 0 -90 -30 C-30 -90 120 -90 160 -10Z" fill="#F07A5A"/>
   ${[0,1,2,3,4].map(i=>`<path d="M${150-i*60} ${-60-((i==1||i==2)?40:0)} q-10 50 -40 70" fill="none" stroke="#C9553A" stroke-width="8" stroke-linecap="round"/>`).join('')}
   <path d="M-120 120 L-200 170 L-150 110 L-220 120Z" fill="#F07A5A"/>
   <circle cx="150" cy="-60" r="14" fill="#0B1F3A"/><circle cx="155" cy="-65" r="4" fill="${C.white}"/>
   <path d="M200 -50 Q300 -160 340 -60 M195 -40 Q320 -110 330 0" fill="none" stroke="#F07A5A" stroke-width="6" stroke-linecap="round"/>
   ${[0,1,2,3].map(i=>`<line x1="${100-i*55}" y1="20" x2="${80-i*55}" y2="80" stroke="#C9553A" stroke-width="7" stroke-linecap="round"/>`).join('')}</g>
   ${[[180,150],[720,420],[700,130]].map(([x,y])=>`<circle cx="${x}" cy="${y}" r="16" fill="none" stroke="#9CD3FF" stroke-width="6"/>`).join('')}`,
 keraton:`${shadow(450,525,320,16)}
   <rect x="160" y="300" width="580" height="220" fill="#C9553A"/>
   ${[0,1,2,3,4,5,6,7,8,9,10,11].map(i=>`<rect x="${168+i*48}" y="${i%2?310:300}" width="34" height="${i%2?18:28}" fill="#B8352A"/>`).join('')}
   ${[0,1,2,3,4].map(r=>[0,1,2,3,4,5,6,7,8,9,10].filter(c=>170+c*52+(r%2)*26+44<=736).map(c=>`<rect x="${170+c*52+(r%2)*26}" y="${340+r*34}" width="44" height="26" fill="#D96A4E" opacity=".55"/>`).join('')).join('')}
   <path d="M370 520 L370 360 Q450 280 530 360 L530 520Z" fill="#0B1F3A"/>
   <path d="M330 300 L450 170 L570 300Z" fill="#7A4A2A"/><path d="M370 210 L450 120 L530 210Z" fill="#5B3420"/>
   <rect x="440" y="90" width="20" height="40" fill="${C.y}"/>
   ${[[240,200],[660,200]].map(([x,y])=>`<g transform="translate(${x} ${y})"><circle r="44" fill="${C.white}"/><circle r="30" fill="#5BB0F0"/><circle r="12" fill="${C.y}"/></g>`).join('')}`,

 keripik:`${shadow(450,525,260,16)}
   <path d="M290 110 L610 110 L640 510 L260 510Z" fill="${C.red}"/><rect x="280" y="96" width="340" height="34" rx="6" fill="${C.red2}"/>
   ${[0,1,2,3,4,5,6,7].map(i=>`<rect x="${290+i*42}" y="100" width="18" height="26" fill="#8C2A20"/>`).join('')}
   <rect x="320" y="200" width="260" height="110" rx="20" fill="${C.y}"/><text x="450" y="272" text-anchor="middle" font-family="Inter Display" font-weight="900" font-size="58" fill="#0B1F3A">PEDAS</text>
   ${[[360,400],[450,380],[540,410],[400,450],[500,455]].map(([x,y],i)=>`<ellipse cx="${x}" cy="${y}" rx="44" ry="26" transform="rotate(${i*25-30} ${x} ${y})" fill="#F3C66B" stroke="#E2483A" stroke-width="6"/>`).join('')}
   <g transform="translate(720 200) rotate(25)"><path d="M0 -70 C40 -60 40 60 0 80 C-30 60 -30 -40 0 -70Z" fill="${C.red}"/><rect x="-8" y="-100" width="16" height="36" rx="6" fill="${C.leaf}"/></g>`,
 batagor:`${plate(450,430,300)}
   ${[[350,380],[460,360],[560,390],[410,420],[520,425]].map(([x,y])=>`<g transform="translate(${x} ${y})"><rect x="-55" y="-40" width="110" height="80" rx="18" fill="#C9862F"/><rect x="-45" y="-30" width="90" height="30" rx="12" fill="#E3A94E"/></g>`).join('')}
   <path d="M300 440 Q450 380 600 440" fill="none" stroke="#7A3E1A" stroke-width="18" stroke-linecap="round" opacity=".85"/>
   <g transform="translate(730 170)"><rect x="-90" y="-80" width="180" height="160" rx="18" fill="#9CD3FF" opacity=".85"/><rect x="-70" y="-60" width="140" height="120" rx="12" fill="#C9862F"/><text y="14" text-anchor="middle" font-family="Inter Display" font-weight="900" font-size="34" fill="${C.white}">FROZEN</text></g>`,
 pie:`${plate(450,440,280)}
   <ellipse cx="450" cy="400" rx="220" ry="70" fill="#C9762B"/><ellipse cx="450" cy="380" rx="200" ry="58" fill="#E3A94E"/>
   ${[-120,-60,0,60,120].map(d=>`<line x1="${450+d}" y1="330" x2="${450+d}" y2="430" stroke="#C9762B" stroke-width="12"/>`).join('')}
   ${[-30,0,30].map(d=>`<line x1="270" y1="${380+d}" x2="630" y2="${380+d}" stroke="#C9762B" stroke-width="12"/>`).join('')}
   <g transform="translate(720 170)"><rect x="-60" y="-70" width="120" height="140" rx="14" fill="${C.white}"/>${[0,1,2,3,4,5,6].map(i=>`<rect x="-40" y="${-40+i*15}" width="${i==0?80:60}" height="6" fill="${i==0?C.red:C.shade}"/>`).join('')}<text y="-48" text-anchor="middle" font-family="Inter Display" font-weight="900" font-size="22" fill="#0B1F3A">14 hari</text></g>`,
 seblak:`${shadow(450,525,260,16)}
   <path d="M300 130 L600 130 L620 510 L280 510Z" fill="${C.y}"/><rect x="290" y="116" width="320" height="30" rx="6" fill="${C.y2}"/>
   <rect x="320" y="200" width="260" height="90" rx="18" fill="${C.red}"/><text x="450" y="262" text-anchor="middle" font-family="Inter Display" font-weight="900" font-size="50" fill="${C.white}">SEBLAK</text>
   ${[[350,370],[430,360],[520,380],[380,430],[470,440],[550,440]].map(([x,y],i)=>`<path d="M${x-40} ${y} q20 -30 40 0 t40 0" fill="none" stroke="#F07A5A" stroke-width="18" stroke-linecap="round" transform="rotate(${i*30} ${x} ${y})"/>`).join('')}
   <g transform="translate(730 260) rotate(-20)"><path d="M0 -70 C40 -60 40 60 0 80 C-30 60 -30 -40 0 -70Z" fill="${C.red}"/><rect x="-8" y="-100" width="16" height="36" rx="6" fill="${C.leaf}"/></g>`,

 hotel:`<g transform="translate(450 0)">${shadow(0,520,300,18)}
   <rect x="-150" y="90" width="300" height="420" rx="12" fill="${C.white}"/>
   <rect x="-170" y="70" width="340" height="40" rx="10" fill="${C.y}"/>
   <text y="100" text-anchor="middle" font-family="Inter Display" font-weight="900" font-size="30" fill="#0B1F3A">HOTEL</text>
   ${[0,1,2,3,4,5].map(r=>[0,1,2,3].map(c=>`<rect x="${-120+c*64}" y="${135+r*56}" width="44" height="36" rx="6" fill="${(r*4+c)%5==2?C.y:'#9FB3CF'}"/>`).join('')).join('')}
   <rect x="-40" y="440" width="80" height="70" rx="8" fill="#0B1F3A"/>
   <g transform="translate(250 360)"><rect x="-70" y="-10" width="140" height="80" rx="16" fill="${C.red}"/><rect x="-50" y="-30" width="100" height="24" rx="10" fill="${C.red2}"/><rect x="-60" y="70" width="10" height="20" fill="#5B3420"/><rect x="50" y="70" width="10" height="20" fill="#5B3420"/></g>
   <g transform="translate(-260 200)"><circle r="60" fill="${C.y}"/><text y="18" text-anchor="middle" font-family="Inter Display" font-weight="900" font-size="54" fill="#0B1F3A">Rp</text></g></g>`,
 kasur:`${shadow(450,520,300,16)}
   <rect x="160" y="300" width="580" height="140" rx="24" fill="${C.white}"/>
   <rect x="160" y="200" width="60" height="300" rx="14" fill="#7A4A2A"/><rect x="680" y="280" width="60" height="220" rx="14" fill="#7A4A2A"/>
   <rect x="240" y="250" width="160" height="70" rx="30" fill="${C.shade}"/>
   <path d="M380 300 L740 300 L740 440 L380 440Z" fill="#33557F"/><path d="M380 300 L740 300 L740 330 L380 330Z" fill="#4C6E9A"/>
   <g transform="translate(700 150)"><circle r="56" fill="${C.y}"/><circle cx="24" cy="-14" r="48" fill="#0B1F3A"/></g>
   ${[[260,120],[340,170],[560,110]].map(([x,y])=>`<text x="${x}" y="${y}" font-family="Inter Display" font-weight="900" font-size="44" fill="${C.white}" opacity=".7">z</text>`).join('')}`,

 pantai:`${shadow(450,525,320,14)}
   <path d="M60 330 C200 300 320 360 460 330 S720 300 840 330 L840 520 L60 520Z" fill="#3B82C4"/>
   <path d="M60 380 C200 350 320 410 460 380 S720 350 840 380" fill="none" stroke="#9CD3FF" stroke-width="8" opacity=".7"/>
   <path d="M60 440 C200 410 320 470 460 440 S720 410 840 440" fill="none" stroke="#9CD3FF" stroke-width="6" opacity=".5"/>
   <path d="M560 330 C600 230 700 200 780 230 C820 250 830 300 840 330Z" fill="${C.leaf2}"/>
   ${[[610,250],[660,220],[720,215],[770,235]].map(([x,y])=>`<circle cx="${x}" cy="${y}" r="38" fill="${C.leaf}"/>`).join('')}
   <path d="M60 500 L380 500 C340 470 260 455 60 470Z" fill="#E9D3B5"/>
   <g transform="translate(200 150)"><circle r="62" fill="${C.y}"/></g>
   <g transform="translate(150 480)"><rect x="-3" y="-120" width="8" height="120" fill="#7A4A2A" transform="rotate(8)"/>${[0,60,120,180,240,300].map(a=>`<path d="M14 -122 q40 -10 60 20" fill="none" stroke="${C.leaf}" stroke-width="10" stroke-linecap="round" transform="rotate(${a} 14 -122)"/>`).join('')}</g>`,
 ngarai:`${shadow(450,525,320,14)}
   <path d="M80 520 L80 120 C160 140 200 220 260 300 L330 520Z" fill="${C.leaf2}"/>
   <path d="M820 520 L820 110 C740 140 700 220 640 300 L570 520Z" fill="${C.leaf2}"/>
   <path d="M80 120 C160 140 200 220 260 300" fill="none" stroke="${C.leaf}" stroke-width="18"/>
   <path d="M820 110 C740 140 700 220 640 300" fill="none" stroke="${C.leaf}" stroke-width="18"/>
   <path d="M330 520 L420 300 L480 300 L570 520Z" fill="#2FB5A0"/>
   <path d="M400 470 q50 -20 100 0" fill="none" stroke="#9CF0E0" stroke-width="6" opacity=".8"/>
   <path d="M240 210 C340 170 560 170 660 210 L660 240 C560 205 340 205 240 240Z" fill="#B8865A"/>
   <g transform="translate(450 455)"><rect x="-26" y="-46" width="14" height="30" rx="6" fill="${C.red}"/><rect x="14" y="-46" width="14" height="30" rx="6" fill="${C.red}"/><circle cx="-19" cy="-56" r="11" fill="#E8B07A"/><circle cx="21" cy="-56" r="11" fill="#E8B07A"/><path d="M-70 -18 L70 -18 L52 6 L-52 6Z" fill="${C.y}"/></g>`,
 rusa:`${shadow(450,525,240,14)}
   <path d="M60 520 L840 520 L840 470 C700 450 200 450 60 470Z" fill="${C.leaf}"/>
   <g transform="translate(430 300)">
   <ellipse cx="0" cy="40" rx="130" ry="60" fill="#B8752F"/>
   <rect x="-100" y="70" width="18" height="140" rx="8" fill="#9E5419"/><rect x="-60" y="70" width="18" height="140" rx="8" fill="#9E5419"/>
   <rect x="60" y="70" width="18" height="140" rx="8" fill="#9E5419"/><rect x="95" y="70" width="18" height="140" rx="8" fill="#9E5419"/>
   <path d="M90 10 L150 -90 L190 -80 L140 30Z" fill="#B8752F"/>
   <ellipse cx="185" cy="-90" rx="48" ry="30" fill="#B8752F"/><circle cx="200" cy="-96" r="7" fill="#0B1F3A"/>
   <path d="M160 -112 L140 -190 M150 -150 L115 -170 M175 -115 L200 -195 M190 -155 L225 -170" stroke="#5B3420" stroke-width="10" stroke-linecap="round"/>
   ${[[-60,20],[-20,50],[20,10],[60,40]].map(([x,y])=>`<circle cx="${x}" cy="${y}" r="9" fill="${C.white}" opacity=".7"/>`).join('')}</g>
   ${[[120,200],[760,170],[700,260]].map(([x,y])=>`<g transform="translate(${x} ${y})"><circle r="46" fill="${C.leaf2}"/><circle cx="30" cy="-20" r="38" fill="${C.leaf}"/><rect x="-6" y="30" width="12" height="80" fill="#7A4A2A"/></g>`).join('')}`,
 kalender:`${shadow(450,525,220,14)}
   <rect x="250" y="110" width="400" height="390" rx="28" fill="${C.white}"/>
   <rect x="250" y="110" width="400" height="100" rx="28" fill="${C.red}"/><rect x="250" y="180" width="400" height="30" fill="${C.red}"/>
   <rect x="320" y="80" width="22" height="70" rx="11" fill="#0B1F3A"/><rect x="558" y="80" width="22" height="70" rx="11" fill="#0B1F3A"/>
   <text x="450" y="182" text-anchor="middle" font-family="Inter Display" font-weight="900" font-size="54" fill="${C.white}">OKTOBER</text>
   <text x="450" y="390" text-anchor="middle" font-family="Inter Display" font-weight="900" font-size="190" fill="#0B1F3A">25</text>
   <text x="450" y="465" text-anchor="middle" font-family="Inter Display" font-weight="900" font-size="54" fill="${C.red}">2012</text>
   <g transform="translate(730 200)"><circle r="56" fill="${C.y}"/><text y="20" text-anchor="middle" font-family="Inter Display" font-weight="900" font-size="58" fill="#0B1F3A">27</text></g>`,
 versi4:`${shadow(450,525,260,14)}
   ${[[150,180,'1'],[330,150,'2'],[570,150,'3'],[750,180,'4']].map(([x,y,t],i)=>`<g transform="translate(${x} ${y})"><circle r="70" fill="${i%2?C.y:C.white}"/><text y="30" text-anchor="middle" font-family="Inter Display" font-weight="900" font-size="88" fill="#0B1F3A">${t}</text></g>`).join('')}
   <g transform="translate(450 390)"><circle r="120" fill="${C.y}"/><circle r="96" fill="${C.y2}"/><text y="48" text-anchor="middle" font-family="Inter Display" font-weight="900" font-size="150" fill="#0B1F3A">?</text></g>`,
 logam:`${shadow(450,520,300,16)}
   <g transform="translate(300 330)"><rect x="-8" y="-210" width="16" height="60" fill="#7A4A2A"/><rect x="-150" y="-215" width="300" height="18" rx="9" fill="#7A4A2A"/>
   <circle r="150" fill="${C.y2}"/><circle r="122" fill="${C.y}"/><circle r="50" fill="${C.y2}"/><circle r="34" fill="${C.y}"/>
   <path d="M-90 -70 q40 -40 90 -40" fill="none" stroke="${C.white}" stroke-width="12" stroke-linecap="round" opacity=".6"/></g>
   <g transform="translate(650 400)"><path d="M-110 100 L110 100 L90 -20 Q0 -60 -90 -20Z" fill="${C.y2}"/><ellipse cx="0" cy="-22" rx="92" ry="26" fill="${C.y}"/>
   <path d="M90 10 C170 -10 180 -80 130 -100" fill="none" stroke="${C.y2}" stroke-width="18" stroke-linecap="round"/>
   <rect x="-20" y="-70" width="40" height="40" rx="10" fill="${C.y2}"/><path d="M-70 30 q70 30 140 0" fill="none" stroke="${C.white}" stroke-width="8" opacity=".5"/></g>`,
 bayi:`${shadow(450,520,220,14)}
   <circle cx="450" cy="300" r="230" fill="${C.y}" opacity=".18"/><circle cx="450" cy="300" r="170" fill="${C.y}" opacity=".22"/>
   <g transform="translate(450 330)"><path d="M-190 60 C-190 -60 -60 -120 60 -100 C170 -80 210 20 190 80 C150 160 -150 170 -190 60Z" fill="${C.white}"/>
   <path d="M-150 70 C-60 30 60 40 170 80" fill="none" stroke="${C.shade}" stroke-width="10"/>
   <circle cx="-90" cy="-40" r="78" fill="#F2C94C"/><circle cx="-112" cy="-48" r="7" fill="#0B1F3A"/><circle cx="-70" cy="-48" r="7" fill="#0B1F3A"/>
   <path d="M-108 -14 q18 14 36 0" fill="none" stroke="#0B1F3A" stroke-width="6" stroke-linecap="round"/><circle cx="-130" cy="-20" r="10" fill="${C.red}" opacity=".35"/><circle cx="-50" cy="-20" r="10" fill="${C.red}" opacity=".35"/>
   <path d="M-150 -90 C-130 -130 -50 -130 -30 -90 C-60 -110 -120 -110 -150 -90Z" fill="${C.y2}"/></g>
   ${[[170,140],[740,120],[760,330],[140,380]].map(([x,y])=>`<path d="M${x} ${y-24} L${x+8} ${y-8} L${x+24} ${y} L${x+8} ${y+8} L${x} ${y+24} L${x-8} ${y+8} L${x-24} ${y} L${x-8} ${y-8}Z" fill="${C.y}"/>`).join('')}`,
 dangiang:`${shadow(450,525,200,14)}
   ${[260,200,140].map((r,i)=>`<circle cx="450" cy="280" r="${r}" fill="none" stroke="${C.y}" stroke-width="${6+i*4}" opacity="${.25+i*.2}" stroke-dasharray="${i==1?'30 20':'none'}"/>`).join('')}
   <g transform="translate(450 300)"><path d="M-90 220 L-60 20 Q0 -10 60 20 L90 220Z" fill="${C.white}"/><circle cy="-50" r="60" fill="#E8B07A"/>
   <path d="M-66 -70 C-60 -130 60 -130 66 -70 C40 -90 -40 -90 -66 -70Z" fill="${C.choc}"/>
   <path d="M-60 40 L-150 -40 M60 40 L150 -40" stroke="#E8B07A" stroke-width="26" stroke-linecap="round"/>
   <circle cx="-158" cy="-50" r="26" fill="${C.y}"/><circle cx="158" cy="-50" r="26" fill="${C.y}"/></g>
   ${[[180,120],[720,130],[150,420],[760,420],[450,40]].map(([x,y])=>`<circle cx="${x}" cy="${y}" r="10" fill="${C.y}"/>`).join('')}`,
 kajene:`${shadow(450,525,280,16)}
   <g transform="translate(450 420)">${[[-180,0],[-60,0],[60,0],[180,0],[-120,-56],[0,-56],[120,-56],[-60,-112],[60,-112],[0,-168]].map(([x,y])=>`<g transform="translate(${x} ${y})"><path d="M-56 30 L-44 -22 L44 -22 L56 30Z" fill="${C.y2}"/><path d="M-44 -22 L44 -22 L34 -34 L-34 -34Z" fill="${C.y}"/><path d="M-30 0 L20 0" stroke="${C.white}" stroke-width="6" opacity=".5"/></g>`).join('')}</g>
   ${[[150,130],[760,110],[780,300]].map(([x,y])=>`<path d="M${x} ${y-30} L${x+10} ${y-10} L${x+30} ${y} L${x+10} ${y+10} L${x} ${y+30} L${x-10} ${y+10} L${x-30} ${y} L${x-10} ${y-10}Z" fill="${C.white}"/>`).join('')}`,
 hujan:`${shadow(450,525,320,14)}
   ${[[170,330,120],[300,290,170],[620,300,150],[750,340,110]].map(([x,h,w])=>`<rect x="${x-w/2}" y="${525-h*0.6}" width="${w}" height="${h*0.6}" rx="8" fill="${C.line}"/>${[0,1,2].map(r=>`<rect x="${x-w/2+18}" y="${525-h*0.6+20+r*40}" width="${w-36}" height="18" rx="4" fill="${C.navy2}"/>`).join('')}`).join('')}
   <g transform="translate(450 170)"><circle cx="-110" cy="20" r="80" fill="${C.white}"/><circle cx="0" cy="-20" r="110" fill="${C.white}"/><circle cx="120" cy="20" r="85" fill="${C.white}"/><rect x="-190" y="20" width="390" height="80" rx="40" fill="${C.white}"/></g>
   ${Array.from({length:16},(_,i)=>{const x=250+i*26+(i%3)*8,y=300+(i%4)*45;return `<path d="M${x} ${y} l-14 36" stroke="#7EB6FF" stroke-width="9" stroke-linecap="round"/>`}).join('')}
   <g transform="translate(620 430)"><path d="M-110 0 A110 90 0 0 1 110 0 Q82 -16 55 0 Q27 -16 0 0 Q-27 -16 -55 0 Q-82 -16 -110 0Z" fill="${C.y}"/><path d="M0 -88 L0 0" stroke="${C.y2}" stroke-width="6"/><path d="M0 0 L0 80 q0 22 -22 22" fill="none" stroke="${C.white}" stroke-width="10" stroke-linecap="round"/></g>`,
 podium:`${shadow(450,525,330,14)}
   ${[[450,1,260,C.y],[290,2,200,C.white],[610,3,160,C.white],[130,4,120,C.line],[770,5,100,C.line]].map(([x,n,h,c])=>`<rect x="${x-70}" y="${510-h}" width="140" height="${h}" rx="10" fill="${c}"/><text x="${x}" y="${510-h+62}" text-anchor="middle" font-family="Inter Display" font-weight="900" font-size="52" fill="#0B1F3A">${n}</text>`).join('')}
   <g transform="translate(450 140)"><path d="M-60 -40 h120 v40 q0 60 -60 60 q-60 0 -60 -60z" fill="${C.y}"/><path d="M-60 -20 q-40 0 -40 30 q0 30 40 30 M60 -20 q40 0 40 30 q0 30 -40 30" fill="none" stroke="${C.y}" stroke-width="10"/><rect x="-14" y="58" width="28" height="30" fill="${C.y2}"/><rect x="-46" y="86" width="92" height="18" rx="6" fill="${C.y2}"/></g>
   <g transform="translate(770 300)"><circle r="62" fill="${C.red}"/><text y="22" text-anchor="middle" font-family="Inter Display" font-weight="900" font-size="64" fill="#fff">#6</text></g>`,
 istana:`${shadow(450,525,330,14)}
   <rect x="140" y="300" width="620" height="210" rx="6" fill="${C.white}"/>
   <path d="M120 300 L450 190 L780 300Z" fill="${C.shade}"/><path d="M160 290 L450 200 L740 290Z" fill="${C.white}"/>
   ${[200,280,360,540,620,700].map(x=>`<rect x="${x-14}" y="310" width="28" height="190" rx="6" fill="${C.shade}"/>`).join('')}
   <rect x="400" y="380" width="100" height="130" rx="50" fill="${C.navy2}"/>
   <rect x="130" y="500" width="640" height="16" rx="4" fill="${C.shade}"/>
   <path d="M450 200 L450 110" stroke="${C.shade}" stroke-width="6"/><rect x="452" y="110" width="70" height="24" fill="${C.red}"/><rect x="452" y="134" width="70" height="24" fill="${C.white}"/>
   ${[[110,180],[800,170]].map(([x,y])=>`<g transform="translate(${x} ${y})"><circle r="44" fill="${C.leaf}"/><circle cx="30" cy="20" r="36" fill="${C.leaf2}"/></g>`).join('')}`,
 naskah:`${shadow(450,525,300,14)}
   <g transform="translate(450 300) rotate(-6)">
   ${[0,1,2].map(i=>`<rect x="-300" y="${-120+i*90}" width="600" height="70" rx="12" fill="#E9C98A" stroke="#B8865A" stroke-width="4"/>
     ${[0,1].map(j=>`<path d="M-250 ${-100+i*90+j*26} ${Array.from({length:12},(_,k)=>`q20 ${k%2?10:-10} 40 0`).join(' ')}" fill="none" stroke="${C.choc}" stroke-width="5" opacity=".75"/>`).join('')}
     <circle cx="0" cy="${-85+i*90}" r="8" fill="${C.choc}"/>`).join('')}
   <path d="M0 -150 L0 180" stroke="${C.red}" stroke-width="6"/></g>
   <g transform="translate(730 150)"><circle r="56" fill="${C.y}"/><text y="18" text-anchor="middle" font-family="Inter Display" font-weight="900" font-size="46" fill="#0B1F3A">kuno</text></g>`,
};
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:900,height:560}});
const only=process.argv.slice(2);for(const [n,g] of Object.entries(S)){if(only.length&&!only.includes(n))continue;
  await p.setContent(`<html><body style="margin:0;background:transparent"><svg xmlns="http://www.w3.org/2000/svg" width="900" height="560" viewBox="0 0 900 560">${g}</svg></body></html>`);
  await p.waitForTimeout(150);await p.screenshot({path:n+'.png',omitBackground:true});}
await b.close()})();
