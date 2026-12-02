const {chromium}=require('playwright');
const player=(x,flip,kit,kit2,skin,hair)=>`<g transform="translate(${x} 0) scale(${flip} 1)">
 <!-- back leg -->
 <path d="M-20 560 L-70 720 L-60 860" stroke="${skin}" stroke-width="44" fill="none" stroke-linecap="round"/>
 <rect x="-96" y="800" width="56" height="90" rx="20" fill="${kit2}"/>
 <path d="M-92 880 l-40 22 h70 z" fill="#111"/>
 <!-- front leg kicking -->
 <path d="M30 560 L130 690 L250 720" stroke="${skin}" stroke-width="46" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
 <rect x="150" y="690" width="90" height="52" rx="20" fill="${kit2}" transform="rotate(10 195 716)"/>
 <path d="M240 700 l60 10 l-6 30 l-60 -6z" fill="#111"/>
 <!-- shorts -->
 <path d="M-60 500 L80 500 L110 620 L20 640 L0 580 L-30 650 L-90 620Z" fill="${kit2}"/>
 <!-- torso -->
 <path d="M-80 260 C-40 230 60 230 100 260 L90 510 L-70 510Z" fill="${kit}"/>
 <path d="M-70 380 L90 380" stroke="#fff" stroke-width="10" opacity=".35"/>
 <!-- arms -->
 <path d="M-70 280 L-170 380 L-200 300" stroke="${skin}" stroke-width="36" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
 <path d="M-75 275 L-140 340" stroke="${kit}" stroke-width="50" stroke-linecap="round"/>
 <path d="M95 280 L190 360 L270 330" stroke="${skin}" stroke-width="36" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
 <path d="M95 275 L150 325" stroke="${kit}" stroke-width="50" stroke-linecap="round"/>
 <!-- head -->
 <rect x="-5" y="200" width="36" height="50" fill="${skin}"/>
 <circle cx="12" cy="150" r="70" fill="${skin}"/>
 <path d="M-58 140 C-60 70 80 60 84 130 C60 105 -20 100 -58 140Z" fill="${hair}"/>
 <circle cx="50" cy="150" r="7" fill="#0B1F3A"/>
</g>`;
const svg=`<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1000" viewBox="0 0 1080 1000">
 <defs><radialGradient id="g"><stop offset="0" stop-color="#FFC72C" stop-opacity=".55"/><stop offset="1" stop-color="#FFC72C" stop-opacity="0"/></radialGradient></defs>
 <circle cx="540" cy="700" r="300" fill="url(#g)"/>
 <ellipse cx="540" cy="930" rx="520" ry="40" fill="#000" opacity=".25"/>
 ${player(190,1,'#D62828','#9E1B1B','#E0A878','#2B1B12')}
 ${player(890,-1,'#0057C8','#0B2E66','#C68A5A','#1A1A1A')}
 <text x="200" y="470" text-anchor="middle" font-family="Inter Display" font-weight="900" font-size="90" fill="#fff">10</text>
 <text x="880" y="470" text-anchor="middle" font-family="Inter Display" font-weight="900" font-size="90" fill="#fff">7</text>
 <g transform="translate(540 735)"><circle r="46" fill="#fff"/><path d="M0 -20 L19 -6 L12 16 L-12 16 L-19 -6Z" fill="#0B1F3A"/>
 <path d="M0 -20 L0 -46 M19 -6 L44 -14 M12 16 L27 38 M-12 16 L-27 38 M-19 -6 L-44 -14" stroke="#0B1F3A" stroke-width="5"/></g>
 ${[[540,600],[480,650],[600,650]].map(([x,y])=>`<path d="M${x} ${y-14} L${x+5} ${y-5} L${x+14} ${y} L${x+5} ${y+5} L${x} ${y+14} L${x-5} ${y+5} L${x-14} ${y} L${x-5} ${y-5}Z" fill="#FFC72C"/>`).join('')}
</svg>`;
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1000}});
await p.setContent(`<html><body style="margin:0;background:transparent">${svg}</body></html>`);await p.waitForTimeout(200);
await p.screenshot({path:'players.png',omitBackground:true});await b.close()})();
