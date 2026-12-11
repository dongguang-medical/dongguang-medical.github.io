/* 長照補助指南的「金額與計算」頁（/subsidy/guide/calculate/）：可選的核定單＋右側面板（預設顯示總共要付多少；點單子上的格子只顯示那一格的說明：身分、組別額度罐、品項上限、期限）、常見自付情況、代碼查詢（打字時跨分類搜尋）。
   頁面 HTML 在 scripts/templates/subsidy-guide-calculate.html；補助數字依 115 年 7 月 1 日新制。 */
{
const $=id=>document.getElementById(id);
const fmt=n=>n.toLocaleString('zh-TW');
const press=(wrap,btn)=>{wrap.querySelectorAll('.opt').forEach(b=>b.setAttribute('aria-pressed',b===btn))};

/* ---------- items data: [code, name, buy, rent, years, cat, exempt] ---------- */
const E=[
['EA01','馬桶增高器／便盆椅／沐浴椅',1200,0,3,'洗澡如廁'],
['EB01','不鏽鋼單支拐杖',1000,0,5,'走路'],['EB02','鋁製單支拐杖',500,0,3,'走路'],['EB03','助行器',800,0,3,'走路'],
['EB04','帶輪助步車、助行椅',3000,300,3,'走路'],
['EC01','輪椅 A款（一般）',3500,0,3,'輪椅'],['EC02','輪椅 B款（輕量）',4000,450,3,'輪椅'],['EC03','輪椅 C款（訂製）',9000,0,3,'輪椅',1],
['EC04','輪椅加「移位」功能',5000,150,3,'輪椅',1],['EC05','輪椅加「仰躺」功能',2000,150,3,'輪椅',1],['EC06','輪椅加「空中傾倒」功能',4000,150,3,'輪椅',1],
['EC07','平面型輪椅背靠',1000,0,3,'輪椅',1],['EC08','曲面適形輪椅背靠',6000,0,3,'輪椅',1],['EC09','輪椅軀幹側支撐架',3000,0,3,'輪椅',1],['EC10','輪椅頭靠',2500,0,3,'輪椅',1],
['EC11','電動輪椅（只能租）',0,2500,0,'輪椅'],['EC12','電動代步車（只能租）',0,1200,0,'輪椅'],
['ED01','移位腰帶',1500,0,3,'移位'],['ED02','移位板',2000,0,5,'移位'],['ED03','人力移位吊帶',4000,0,3,'移位'],['ED04','移位滑墊 A款',3000,0,5,'移位'],['ED05','移位滑墊 B款',8000,0,5,'移位'],['ED06','移位轉盤',2000,0,3,'移位'],['ED07','移位機（含吊帶）',40000,2000,10,'移位'],['ED08','移位機吊帶（更換）',6000,0,3,'移位'],
['EE01','電話擴音器',2000,0,5,'聽力警示'],['EE02','電話閃光震動器',2000,0,5,'聽力警示'],['EE03','火警閃光警示器',2000,0,5,'聽力警示'],['EE04','門鈴閃光器',2000,0,5,'聽力警示'],['EE05','無線震動警示器',2000,0,5,'聽力警示'],
['EF01','穿衣輔具',500,0,3,'生活'],['EF02','居家生活輔具',500,0,3,'生活'],['EF03','吃飯輔具',500,0,3,'生活'],
['EG01','氣墊床 A款',8000,300,3,'床墊坐墊',1],['EG02','氣墊床 B款',12000,500,3,'床墊坐墊',1],
['EG03','輪椅座墊 A（塑膠氣囊）',5000,0,2,'床墊坐墊',1],['EG04','輪椅座墊 B（橡膠氣囊）',10000,0,2,'床墊坐墊',1],['EG05','輪椅座墊 C（液態凝膠）',10000,0,2,'床墊坐墊',1],['EG06','輪椅座墊 D（固態凝膠）',8000,0,5,'床墊坐墊',1],['EG07','輪椅座墊 E（填充氣囊）',8000,0,5,'床墊坐墊',1],['EG08','輪椅座墊 F（交替充氣）',5000,0,3,'床墊坐墊',1],['EG09','輪椅座墊 G（量製）',10000,0,3,'床墊坐墊',1],
['EH01','居家照顧床',8000,1000,5,'照顧床'],['EH02','照顧床加床面升降',5000,200,5,'照顧床'],['EH03','照顧床加電動升降',5000,500,5,'照顧床'],
['EH04','爬梯機（按趟租）',0,700,0,'照顧床'],['EH05','爬梯機（按月租）',0,4000,0,'照顧床']
];
const G2=['EA01','EB01','EB02','EB03'];

/* ---------- home modification data: [code,name,cap,0,years,cat] ---------- */
const F=[
['FA08','反光貼條或消光處理',3000,0,3],['FA13','水龍頭',3000,0,10],['FA15','改善洗臉台',3000,0,10],['FA17','壁掛式淋浴台',5000,0,10],['FA18','改善流理台',15000,0,10],['FA19','抽油煙機位置調整',1000,0,10],
['FA22','固定式扶手（每10公分）',160,0,10],['FA23','可動式扶手（每支）',3600,0,10],['FA24','床邊扶手',1000,0,10],['FA25','門檻斜角（單側）',1000,0,10],
['FA26','斜坡板 未滿90公分',3500,0,10],['FA27','斜坡板 90～120公分',5000,0,10],['FA28','斜坡板 120～150公分',7000,0,10],['FA29','斜坡板 150公分以上',10000,0,10],
['FA30','高低差改善 10公分以下',3500,0,10],['FA31','高低差改善 10～20公分',5000,0,10],['FA32','高低差改善 20～30公分',7000,0,10],['FA33','高低差改善 超過30公分',10000,0,10],
['FA34','防滑地磚',6000,0,10],['FA35','防滑措施',2000,0,3],['FA36','新增隔間（每平方公尺）',800,0,10],['FA37','門 簡易型',7000,0,10],['FA38','門 進階型',10000,0,10],
['FA39','截水槽',6000,0,10],['FA40','改善浴缸',7000,0,10],['FA41','改善馬桶',5000,0,10],['FA42','馬桶背靠',2000,0,10],['FA43','移動式身體清洗槽（局部）',2000,0,3],['FA44','移動式身體清洗槽（全身）',5000,0,3]
].map(r=>[...r,'居家改善']);
const BY=Object.fromEntries([...E,...F].map(r=>[r[0],r]));

/* ---------- drawings for items without a photo ---------- */
const O='var(--accent)',B='var(--text-sub)',D2='var(--text-main)',SA='var(--line-border)',W='var(--bg-card)';
const svg=(b,v='0 0 120 120')=>`<svg viewBox="${v}" role="img" aria-hidden="true">${b}</svg>`;
const ART={
 grab:svg(`<rect x="10" y="10" width="100" height="100" rx="8" fill="${SA}"/><path d="M10 24h100M10 46h100M10 68h100M10 90h100M40 10v14M80 24v22M40 46v22M80 68v22" stroke="${W}" stroke-width="2"/><rect x="30" y="28" width="10" height="70" rx="5" fill="${O}"/><rect x="30" y="88" width="60" height="10" rx="5" fill="${O}"/><circle cx="35" cy="32" r="7" fill="${B}"/><circle cx="35" cy="93" r="7" fill="${B}"/><circle cx="85" cy="93" r="7" fill="${B}"/><rect x="33" y="30" width="3" height="56" fill="${W}" opacity=".5"/>`),
 slip:svg(`<path d="M8 70h104v40H8z" fill="${SA}"/><path d="M8 70h104" stroke="${B}" stroke-width="3"/>${[0,1,2,3,4,5].map(i=>`<rect x="${14+i*16}" y="78" width="10" height="26" rx="3" fill="${O}" opacity=".85"/>`).join('')}<path d="M38 22c10-6 26-4 30 8l6 24c2 8-4 14-12 14H40c-8 0-12-6-10-12z" fill="${B}"/><path d="M60 40c2 8 6 12 14 14" stroke="${D2}" stroke-width="3" fill="none"/><path d="M84 30l14-8M86 44l16-2" stroke="${O}" stroke-width="5" stroke-linecap="round"/>`),
 cushion:svg(`<ellipse cx="60" cy="98" rx="48" ry="8" fill="${D2}" opacity=".15"/><rect x="14" y="44" width="92" height="50" rx="20" fill="${B}"/><rect x="18" y="40" width="84" height="44" rx="18" fill="${O}"/>${[0,1,2,3].map(c=>[0,1].map(r=>`<circle cx="${33+c*18}" cy="${54+r*16}" r="7" fill="${W}" opacity=".45"/>`).join('')).join('')}`),
 scooter:svg(`<ellipse cx="60" cy="104" rx="50" ry="6" fill="${D2}" opacity=".15"/><path d="M22 84h66l8-14H40z" fill="${O}"/><rect x="40" y="46" width="30" height="12" rx="5" fill="${B}"/><rect x="62" y="30" width="8" height="30" rx="4" fill="${B}"/><path d="M90 70l6-44" stroke="${D2}" stroke-width="6" stroke-linecap="round"/><path d="M86 26h18" stroke="${D2}" stroke-width="6" stroke-linecap="round"/><path d="M46 70V58" stroke="${D2}" stroke-width="6"/><circle cx="32" cy="92" r="12" fill="${D2}"/><circle cx="32" cy="92" r="4" fill="${SA}"/><circle cx="92" cy="92" r="12" fill="${D2}"/><circle cx="92" cy="92" r="4" fill="${SA}"/>`),
 board:svg(`<rect x="6" y="56" width="44" height="30" rx="4" fill="${SA}"/><rect x="6" y="48" width="44" height="12" rx="5" fill="${W}" stroke="${B}" stroke-width="2"/><rect x="74" y="58" width="38" height="8" rx="3" fill="${B}"/><rect x="104" y="28" width="8" height="38" rx="3" fill="${B}"/><circle cx="90" cy="92" r="16" fill="none" stroke="${D2}" stroke-width="5"/><path d="M28 52l66 10" stroke="${O}" stroke-width="12" stroke-linecap="round"/><path d="M28 48l66 10" stroke="${W}" stroke-width="2" opacity=".6"/>`),
 turn:svg(`<ellipse cx="60" cy="84" rx="46" ry="16" fill="${B}"/><ellipse cx="60" cy="78" rx="46" ry="16" fill="${O}"/><ellipse cx="60" cy="78" rx="30" ry="10" fill="none" stroke="${W}" stroke-width="2" opacity=".6"/><path d="M42 74c0-10 4-14 10-14s8 6 6 14zM62 74c0-10 4-14 10-14s8 6 6 14z" fill="${D2}"/><path d="M96 46a40 20 0 0 1-8 18" stroke="${D2}" stroke-width="4" fill="none"/><path d="M84 62l6 4 2-8" stroke="${D2}" stroke-width="4" fill="none" stroke-linejoin="round"/>`),
 lift:svg(`<ellipse cx="60" cy="108" rx="48" ry="5" fill="${D2}" opacity=".15"/><path d="M20 104h44" stroke="${D2}" stroke-width="7" stroke-linecap="round"/><path d="M28 104V24" stroke="${B}" stroke-width="10" stroke-linecap="round"/><path d="M28 24h62" stroke="${B}" stroke-width="10" stroke-linecap="round"/><path d="M28 70l22-30" stroke="${O}" stroke-width="7" stroke-linecap="round"/><path d="M88 24v14" stroke="${D2}" stroke-width="3"/><path d="M74 40h28l-6 34H80z" fill="${O}"/><circle cx="88" cy="52" r="8" fill="${SA}"/><circle cx="20" cy="104" r="5" fill="${D2}"/><circle cx="62" cy="104" r="5" fill="${D2}"/>`),
 ramp:svg(`<path d="M6 100h108" stroke="${B}" stroke-width="4"/><rect x="84" y="62" width="30" height="38" fill="${SA}"/><path d="M14 100L84 62v38z" fill="${O}"/><path d="M14 100L84 62" stroke="${W}" stroke-width="3" opacity=".6"/>${[0,1,2,3].map(i=>`<path d="M${30+i*14} ${93-i*7.6}l6 6" stroke="${W}" stroke-width="3" opacity=".6"/>`).join('')}<circle cx="44" cy="70" r="14" fill="none" stroke="${D2}" stroke-width="5"/><path d="M44 56l-8-22h-6" stroke="${D2}" stroke-width="5" fill="none" stroke-linecap="round"/>`),
 door:svg(`<rect x="34" y="12" width="52" height="86" rx="3" fill="${B}"/><rect x="40" y="18" width="40" height="80" fill="${SA}"/><circle cx="72" cy="60" r="4" fill="${B}"/><rect x="34" y="94" width="52" height="8" fill="${D2}"/><path d="M6 106h108" stroke="${B}" stroke-width="4"/><path d="M14 106l20-10v10zM106 106l-20-10v10z" fill="${O}"/>`),
 stair:svg(`<path d="M6 108h28V86h22V64h22V42h22V20h14v88H6z" fill="${SA}"/><path d="M6 108h28V86h22V64h22V42h22V20h14" fill="none" stroke="${B}" stroke-width="3"/><rect x="40" y="40" width="34" height="40" rx="8" fill="${O}" transform="rotate(-8 57 60)"/><rect x="46" y="26" width="22" height="18" rx="6" fill="${D2}"/><circle cx="46" cy="84" r="8" fill="${D2}"/><circle cx="72" cy="78" r="8" fill="${D2}"/>`),
 phone:svg(`<rect x="22" y="40" width="58" height="62" rx="10" fill="${B}"/><rect x="30" y="62" width="42" height="32" rx="4" fill="${SA}"/>${[0,1,2].map(c=>[0,1].map(r=>`<rect x="${34+c*13}" y="${66+r*14}" width="9" height="9" rx="2" fill="${B}"/>`).join('')).join('')}<path d="M16 44c0-14 10-22 35-22s35 8 35 22l-14 2c0-6-6-10-21-10s-21 4-21 10z" fill="${D2}"/><path d="M90 52c6 4 6 16 0 20M98 44c12 8 12 28 0 36M106 36c18 12 18 40 0 52" stroke="${O}" stroke-width="5" fill="none" stroke-linecap="round"/>`),
 bell:svg(`<rect x="42" y="30" width="36" height="56" rx="10" fill="${B}"/><circle cx="60" cy="58" r="11" fill="${O}"/><circle cx="60" cy="58" r="5" fill="${W}"/>${[[20,30,32,40],[100,30,88,40],[14,58,30,58],[106,58,90,58],[20,86,32,76],[100,86,88,76]].map(a=>`<path d="M${a[0]} ${a[1]}L${a[2]} ${a[3]}" stroke="${O}" stroke-width="6" stroke-linecap="round"/>`).join('')}`),
 fire:svg(`<ellipse cx="60" cy="30" rx="36" ry="10" fill="${B}"/><path d="M28 30v14c0 6 14 10 32 10s32-4 32-10V30" fill="${SA}" stroke="${B}" stroke-width="3"/><circle cx="60" cy="46" r="6" fill="var(--accent-danger)"/><path d="M60 62v14M40 60l-8 12M80 60l8 12M24 52l-12 6M96 52l12 6" stroke="${O}" stroke-width="6" stroke-linecap="round"/><path d="M60 82c-10 10-12 18-4 26 2-6 6-8 6-8s2 4 0 8c10-4 10-16-2-26z" fill="${O}"/>`),
 spoon:svg(`<ellipse cx="44" cy="30" rx="16" ry="20" fill="${SA}" stroke="${B}" stroke-width="3"/><path d="M48 48c4 14 4 22 10 32" stroke="${B}" stroke-width="5" fill="none"/><rect x="50" y="74" width="22" height="40" rx="11" fill="${O}" transform="rotate(-18 61 94)"/>${[0,1,2].map(i=>`<path d="M${56+i*5} ${80+i*2}l8 26" stroke="${W}" stroke-width="2" opacity=".5"/>`).join('')}<path d="M86 30c10 0 14 8 14 16v58" stroke="${B}" stroke-width="5" fill="none"/><rect x="92" y="70" width="16" height="44" rx="8" fill="${O}"/>`),
 sock:svg(`<path d="M30 20h26v52c0 10 6 16 18 16h22c8 0 12 6 12 12s-4 12-12 12H66c-24 0-36-14-36-36z" fill="${O}"/><path d="M30 34h26" stroke="${W}" stroke-width="4" opacity=".6"/><path d="M20 12c0 30 4 40 14 46M66 12c0 30-4 40-14 46" stroke="${B}" stroke-width="4" fill="none"/>`),
 seat:svg(`<rect x="22" y="70" width="76" height="12" rx="4" fill="${W}" stroke="${B}" stroke-width="3"/><path d="M30 82l-6 28M90 82l6 28" stroke="${B}" stroke-width="5" stroke-linecap="round"/><ellipse cx="60" cy="66" rx="30" ry="10" fill="${O}"/><ellipse cx="60" cy="64" rx="14" ry="4" fill="${D2}"/><rect x="40" y="26" width="40" height="34" rx="6" fill="${SA}" stroke="${B}" stroke-width="3"/>`)
};
const img=n=>`<img src="/assets/images/subsidy-guide/${n}.webp" alt="" loading="lazy">`;
const PIC={EB01:img('cane'),EB02:img('cane'),EB03:img('walker'),EB04:img('rollator'),EA01:img('stool'),EC01:img('wc'),EC02:img('wclight'),EC05:img('wcrecline'),EC12:ART.scooter,EC11:ART.scooter,EH01:img('bed'),EG01:img('mattress'),EG02:img('mattress'),ED01:img('belt'),ED02:ART.board,ED06:ART.turn,ED07:ART.lift,EH04:ART.stair,EH05:ART.stair,EE01:ART.phone,EE04:ART.bell,EE03:ART.fire,EE02:ART.phone,EE05:ART.bell,EF01:ART.sock,EF02:ART.spoon,EF03:ART.spoon,EG03:ART.cushion,EG04:ART.cushion,EG05:ART.cushion,EG06:ART.cushion,EG07:ART.cushion,EG08:ART.cushion,EG09:ART.cushion,FA22:ART.grab,FA23:ART.grab,FA24:img('rail'),FA35:ART.slip,FA34:ART.slip,FA25:ART.door,FA26:ART.ramp,FA27:ART.ramp,FA28:ART.ramp,FA29:ART.ramp,FA30:ART.door,FA41:ART.seat};

/* ---------- 核定單＋計算：單子上的下拉選單決定數字，點哪一格，右邊就換成那一格的圖解 ---------- */
const IDS=[['第三類','一般戶',.3],['第二類','',.1],['第一類','低收、中低收入戶',0]];
const QR={1:[['能用在','一般輔具＋居家改善'],['居家改善','可以用到 4 萬'],['適合','大多數人']],2:[['能用在','智慧科技輔具（多為租用）'],['一般輔具','只能買便盆椅、沐浴椅、拐杖、助行器'],['居家改善','最多 2 萬']]};
const opt=r=>`<option value="${r[0]}">${r[0]} ${r[1]}（上限 ${fmt(r[2])}）</option>`;
$('sItem').innerHTML=`<optgroup label="輔具">${E.filter(r=>r[2]>0).map(opt).join('')}</optgroup><optgroup label="居家改善">${F.map(opt).join('')}</optgroup>`;
$('sItem').value='EH01';
const USED=[0,10000,30000];let used=0;
$('usedOpts').innerHTML=USED.map((v,i)=>`<button class="opt" type="button" data-v="${v}" aria-pressed="${i===0}">${v?fmt(v)+' 元':'還沒用過'}</button>`).join('');
$('usedOpts').onclick=e=>{const b=e.target.closest('.opt');if(!b)return;used=+b.dataset.v;press($('usedOpts'),b);calc()};
const setPriceRange=()=>{const r=BY[$('sItem').value];const max=Math.max(2000,Math.ceil(r[2]*1.6/1000)*1000);$('price').max=max;$('price').step=max>20000?500:100;$('price').value=Math.round(r[2]*1.5/100)*100};
/* k＝0～3：只顯示核定單那一格的說明；k＝'S'：總共要付多少（售價、已用額度、誰付多少） */
const showPane=k=>{$('paper').querySelectorAll('.srow').forEach(r=>{const on=+r.dataset.k===k;r.classList.toggle('on',on);r.querySelector('.sk').setAttribute('aria-pressed',on)});$('sumBtn').setAttribute('aria-pressed',k==='S');['S',0,1,2,3].forEach(i=>$('pane'+i).hidden=i!==k)};
$('sumBtn').onclick=()=>showPane('S');
$('sexp').addEventListener('click',e=>{if(e.target.closest('.tosum')){showPane('S');if(matchMedia('(max-width:760px)').matches)$('sexp').scrollIntoView({behavior:'smooth',block:'start'})}});
$('paper').addEventListener('click',e=>{const r=e.target.closest('.srow');if(r)showPane(+r.dataset.k)});
$('paper').addEventListener('focusin',e=>{const r=e.target.closest('.srow');if(r&&e.target.tagName==='SELECT')showPane(+r.dataset.k)});
['sId','sGrp','sExp'].forEach(id=>$(id).onchange=calc);
$('sItem').onchange=()=>{setPriceRange();calc()};
$('price').oninput=calc;
const setJar=g=>{
  // 罐子內部 y 90..360（270px）：6 萬＝滿，4 萬＝2/3
  $('fillA').style.transform=`translateY(${g===1?360-270*(4/6):92}px)`;
  $('fillB').style.transform=g===2?`translateY(${360-270*(2/6)}px)`:'translateY(400px)';
  $('lblA').setAttribute('y',g===1?285:200);
  $('lblA').textContent=g===1?'輔具＋居改':'智慧輔具＋4種';
  $('lblB').setAttribute('opacity',g===2?1:0);
};
function calc(){
  const rate=+$('sId').value,g=+$('sGrp').value,exp=$('sExp').value==='1';
  const r=BY[$('sItem').value],P=+$('price').value,cap=r[2],ex=!!r[6],isF=r[0].startsWith('FA');
  const Q=g===1?40000:60000;
  let rem=Math.max(0,Q-used);
  if(g===2&&isF) rem=Math.min(rem,20000);
  const notG2=g===2&&!isF&&!G2.includes(r[0]);
  const no=exp||notG2; // 這次完全不能補助
  const inCap=Math.min(P,cap),covered=no?0:Math.min(inCap,rem),rr=ex?0:rate;
  const me=Math.floor(covered*rr),gov=covered-me,gapCap=no?0:P-inCap,gapQ=no?0:inCap-covered,gap=P-covered,you=P-gov;
  const pc=x=>x/P*100;
  $('priceTxt').textContent=fmt(P)+' 元';$('vP').textContent=fmt(P);
  const lab=(t,v,w,cls,min)=>`<div class="${cls}" style="flex-basis:${w}%">${w>=min?t+'<b>'+fmt(v)+'</b>':(w>=7?'<b>'+fmt(v)+'</b>':'')}</div>`;
  $('topRow').innerHTML=(gov?lab('政府付',gov,pc(gov),'c-gov',16):'')+(you?lab('你付',you,pc(you),'c-you',16):'');
  const seg=(t,w,cls)=>w>0?`<div class="${cls}" style="flex-basis:${w}%">${w>=14?t:''}</div>`:'';
  const gapT=no?'不能補助':(pc(gap)>=26&&!(gapCap&&gapQ)?(gapQ?'額度不夠':'超過上限'):'超過');
  $('bar2').innerHTML=seg('政府',pc(gov),'s-gov')+seg(pc(me)>=24?'自付 '+Math.round(rr*10)+' 成':'自付',pc(me),'s-me')+seg(gapT,pc(gap),'s-gap');
  $('botRow').innerHTML=(covered?lab('從額度扣',covered,pc(covered),'c-q',18):'')+(gap?lab('不扣額度',gap,pc(gap),'c-noq',18):'');
  const parts=[];if(me)parts.push(`自付 ${Math.round(rr*10)} 成 ${fmt(me)}`);if(gapCap)parts.push(`超過上限 ${fmt(gapCap)}`);if(gapQ)parts.push(`額度不夠 ${fmt(gapQ)}`);if(no)parts.push(exp?'過期不能補助':'這組不能買');
  $('vSum').innerHTML=`你總共付 <b>${fmt(you)} 元</b>${parts.length>1?`<small>${parts.join(' ＋ ')}</small>`:''}`;

  /* 1 長照身分 */
  $('p0rows').innerHTML=IDS.map(d=>`<li class="${d[2]===rate?'cur':''}"><span>${d[0]}${d[1]?'（'+d[1]+'）':''}</span><span>${d[2]?'自付 '+d[2]*10+' 成':'不用付'}</span></li>`).join('');
  $('p0step').innerHTML=ex?`你選的「${r[1]}」<b>免部分負擔</b>：補助範圍內的錢全部由政府付，不管哪一類身分都一樣。`
    :`以「${r[1]}」為例，補助上限 <b>${fmt(cap)}</b> 元 × ${rate?Math.round(rate*10)+' 成':'0'} ＝ 你付 <b>${fmt(Math.floor(cap*rate))}</b> 元，其餘 <b>${fmt(cap-Math.floor(cap*rate))}</b> 元政府付。`;

  /* 2 給付組別 */
  setJar(g);
  $('jarcap').innerHTML=`<div class="big">${fmt(Q)} 元</div><div>每 3 年</div>`;
  $('qrows').innerHTML=QR[g].map(x=>`<li><span>${x[0]}</span><span>${x[1]}</span></li>`).join('');
  const before=Math.max(0,Q-used),after=before-covered;
  $('qBefore').style.width=before/Q*100+'%';$('qB').textContent=fmt(before)+' 元';
  $('qAfter').style.width=after/Q*100+'%';$('qUsed').style.width=covered/Q*100+'%';$('qA').textContent=fmt(after)+' 元';
  $('p1step').innerHTML='每買一樣，就從額度扣掉補助範圍內的錢（政府付＋你的自付額），超過上限的部分不扣。選了組別，<b>3 年內不能換</b>。'
    +(notG2?` 你選的「${r[1]}」<b>第二組不能用額度買</b>。`:'');
  let n=notG2?`第二組的一般輔具只能買便盆椅、沐浴椅、拐杖、助行器，<b>這一項不能用額度買</b>。`
    :exp?'過了有效期限才買，不能請款。'
    :`這次從額度扣 <b>${fmt(covered)}</b> 元（政府付＋你的自付額），超過上限的部分不扣。`;
  if(g===2&&isF) n+=' 第二組的居家改善最多只能用 <b>2 萬</b>。';
  if(gapQ) n+=` 額度只剩 <b>${fmt(rem)}</b> 元，不夠的 <b>${fmt(gapQ)}</b> 元自己付。`;
  $('sNote').innerHTML=n;

  /* 3 核定項目 */
  const pic=PIC[r[0]]&&PIC[r[0]].startsWith('<img')?PIC[r[0]].replace('<img','<img class="th"'):'';
  $('p2item').innerHTML=`${pic}<div class="c">${r[0]}</div><h3>${r[1]}</h3><div class="p"><span>補助上限 <b>${fmt(cap)}</b></span></div>${r[4]?`<div style="color:var(--text-sub)">${r[4]} 年內不能再申請</div>`:''}${ex?'<span class="tag">免部分負擔</span>':''}${G2.includes(r[0])?'<span class="tag">兩組都能用</span>':''}`;
  $('p2step').innerHTML=`店家售價超過 <b>${fmt(cap)}</b> 元的部分自己付，也不扣額度。`+(notG2?' 第二組不能用額度買這一項。':'');

  /* 4 有效期限 */
  $('p3step').innerHTML=exp?'過了期限才買，<b>不能請款</b>，全部自己付。要重新申請、重新核定後再買。'
    :'在期限內買好、交貨，店家才能幫你請款。單子快到期還沒決定買哪一款，先跟店家或個管師說。';
}
setPriceRange();calc();showPane('S');

/* ---------- traps ---------- */
const no='<svg viewBox="0 0 56 56"><circle cx="28" cy="28" r="25" fill="var(--accent-danger)"/><path d="M19 19l18 18M37 19L19 37" stroke="var(--text-on-color)" stroke-width="6" stroke-linecap="round"/></svg>';
const T=[
 ['價錢超過補助上限','超過的部分自己付。買之前先問清楚上限。'],
 ['3 年額度用完了','超過的部分自己付，要等 3 年後才補滿。'],
 ['買了核定單上沒有的','只有核定單上的項目能補助。'],
 ['過了有效期限才買','要在期限內買好，過期可能不能請款。'],
 ['身障補助已經領過同類','不能換名字、換款式重複申請。']
];
$('trapList').innerHTML=T.map(t=>`<button class="trap" aria-expanded="false">${no}<span><b>${t[0]}</b><span class="tap">點看怎麼辦</span><span class="a">${t[1]}</span></span></button>`).join('');
$('trapList').onclick=e=>{const b=e.target.closest('.trap');if(!b)return;const o=b.getAttribute('aria-expanded')==='true';b.setAttribute('aria-expanded',!o);b.querySelector('.tap').style.display=o?'':'none'};

/* ---------- lookup ---------- */
const cats=[...new Set(E.map(r=>r[5])),'全部'];let cat='走路';
$('cats').innerHTML=cats.map((c,i)=>`<button class="opt" data-c="${c}" aria-pressed="${c===cat}">${c}</button>`).join('');
$('cats').onclick=e=>{const b=e.target.closest('.opt');if(!b)return;cat=b.dataset.c;press($('cats'),b);list()};
$('q').oninput=list;
function list(){
 const q=$('q').value.trim();
 const rs=E.filter(r=>(q||cat==='全部'||r[5]===cat)&&(!q||r[1].includes(q)||r[0].toLowerCase().includes(q.toLowerCase())||r[5].includes(q)));
 $('items').innerHTML=rs.length?rs.map(r=>`<div class="item">${PIC[r[0]]&&PIC[r[0]].startsWith('<img')?PIC[r[0]].replace('<img','<img class="th"'):''}<div class="c">${r[0]}</div><h3>${r[1]}</h3><div class="p">${r[2]?`<span>買 <b>${fmt(r[2])}</b></span>`:''}${r[3]?`<span>租 <b>${fmt(r[3])}</b>／${r[0]==='EH04'?'趟':'月'}</span>`:''}</div>${r[4]?`<div style="font-size:var(--font-size-base);color:var(--text-sub)">${r[4]} 年內不能再申請</div>`:''}${r[6]?'<span class="tag">免自付額</span>':''}${G2.includes(r[0])?'<span class="tag">兩組都能用</span>':''}</div>`).join(''):'<p class="empty">找不到，換個字試試，或直接問店員。</p>';
}
list();
}
