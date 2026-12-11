/* 長照輔具補助指南（/subsidy/guide/）：主頁＋三步驟切換、核定單說明、額度罐、自付試算、常見自付情況、代碼查詢。
   頁面 HTML 在 scripts/templates/subsidy-guide.html；補助數字依 115 年 7 月 1 日新制。 */
{
const $=id=>document.getElementById(id);
const fmt=n=>n.toLocaleString('zh-TW');
const press=(wrap,btn)=>{wrap.querySelectorAll('.opt').forEach(b=>b.setAttribute('aria-pressed',b===btn))};

/* ---------- jar ---------- */
let setGroup=g=>{
  $('g1').setAttribute('aria-pressed',g===1);$('g2').setAttribute('aria-pressed',g===2);
  // jar inner spans y 90..360 (270px). 6萬 = full, 4萬 = 2/3.
  const top=g===1?360-270*(4/6):92;
  $('fillA').style.transform=`translateY(${top}px)`;
  $('fillB').style.transform=g===2?`translateY(${360-270*(2/6)}px)`:'translateY(400px)';
  $('lblA').setAttribute('y',g===1?285:200);
  $('lblA').textContent=g===1?'輔具＋居改':'智慧輔具＋4種';
  $('lblB').setAttribute('opacity',g===2?1:0);
  $('jarcap').innerHTML=g===1
   ?'<div class="big">40,000 元</div><div>一般輔具、居家改善都能用</div>'
   :'<div class="big">60,000 元</div><div>智慧科技輔具＋便盆椅、拐杖、助行器；居改最多 2 萬</div>';
};
$('g1').onclick=()=>setGroup(1);$('g2').onclick=()=>setGroup(2);
const QR={1:[['能用在','一般輔具＋居家改善'],['居家改善','可以用到 4 萬'],['適合','大多數人']],2:[['能用在','智慧科技輔具（多為租用）'],['一般輔具','只能買便盆椅、沐浴椅、拐杖、助行器'],['居家改善','最多 2 萬']]};
const _sg=setGroup;
setGroup=g=>{_sg(g);$('qrows').innerHTML=QR[g].map(r=>`<li><span>${r[0]}</span><span>${r[1]}</span></li>`).join('')};
setGroup(1);
const SX=[['長照身分','決定你自己付幾成：第一類不用付、第二類付 1 成、第三類（一般戶）付 3 成。','下面的試算可以直接選。'],['給付組別','第一組每 3 年 4 萬，第二組每 3 年 6 萬。','差在哪，看下一段的比較。'],['核定項目','只能買單子上寫的項目。代碼（像 EH01）就是項目編號。','把這張單子帶來店裡，我們幫你挑符合規格的款式。'],['有效期限','要在期限內買好、交貨。','過期可能不能請款，就要自己付。']];
const showX=k=>{$('paper').querySelectorAll('.srow').forEach(b=>b.setAttribute('aria-pressed',+b.dataset.k===k));$('sexp').innerHTML=`<h3>${k+1}. ${SX[k][0]}</h3><p>${SX[k][1]}</p><p style="color:var(--text-sub)">${SX[k][2]}</p>`};
$('paper').onclick=e=>{const b=e.target.closest('.srow');if(b)showX(+b.dataset.k)};
showX(0);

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

/* ---------- needs: [title, scene, intro, items[[label, code(s), why, picOverride]]] ---------- */
const N=[
 ['走路不穩',img('s-walk'),'怕跌倒、走一段就累。由輕到重：',[['拐杖','EB01','單手撐，還能自己走'],['助行器','EB03','兩手撐，比拐杖更穩'],['帶輪助步車','EB04','走累了可以坐下休息']]],
 ['洗澡、上廁所',img('s-bath'),'浴室最容易滑倒。',[['洗澡椅','EA01','坐著洗，不用久站'],['便盆椅','EA01','放床邊，晚上不用走去廁所',img('commode')],['浴室扶手','FA22','起身、坐下有地方抓']]],
 ['要坐輪椅',img('s-wc'),'走不遠，或出門要人推。',[['一般輪椅','EC01','在家、短程使用'],['輕量輪椅','EC02','好收、好搬上車'],['輪椅座墊','EG03','久坐防屁股壓傷']]],
 ['長期躺床',img('s-bed'),'大部分時間在床上。',[['居家照顧床','EH01','床可以升降、坐起'],['氣墊床','EG01','防止壓瘡（褥瘡）'],['床邊扶手','FA24','起身、翻身有地方抓']]],
 ['上下床、換位置',ART.board,'從床到輪椅需要人扶。由輕到重：',[['移位腰帶','ED01','照顧者抓腰帶，比較好施力'],['移位板','ED02','坐得穩但站不起來，從床滑到輪椅'],['移位機','ED07','完全站不起來，用機器吊起來']]],
 ['家門口有高低差',ART.ramp,'門檻、台階讓輪椅過不去。',[['斜坡板','FA26','台階放斜坡，輪椅能上下'],['門檻斜角','FA25','小門檻削成斜坡，不絆腳'],['爬梯機（租）','EH04','住樓上沒電梯，要上下樓']]]
];
const limTxt=r=>{const a=[];if(r[2])a.push(`<span style="white-space:nowrap">${r[0].startsWith('FA')?'補助上限':'買'} <b>${fmt(r[2])}</b></span>`);if(r[3])a.push(`<span style="white-space:nowrap">租 <b>${fmt(r[3])}</b>／${r[0]==='EH04'?'趟':'月'}</span>`);return a.join('　')};
const est=r=>{const base=r[2]||r[3];if(r[6])return '<div class="est">上限內<b>免自付</b></div>';if(base<500)return '';return `<div class="est">一般戶大約自付 <span style="white-space:nowrap"><b>${fmt(Math.floor(base*.3))}</b> 元${r[2]?'':(r[0]==='EH04'?'／趟':'／月')}</span></div>`};
$('needs').innerHTML=N.map((n,i)=>`<button class="need" data-i="${i}" aria-pressed="${i===0}">${n[1].replace('<img','<img class="ph"').replace('<svg','<svg class="ph"')}<span>${n[0]}</span></button>`).join('');
const showN=i=>{const n=N[i];
 $('needs').querySelectorAll('.need').forEach((b,j)=>b.setAttribute('aria-pressed',j===i));
 $('panel').innerHTML=`<h3>${n[0]}：常見會用到</h3><p>${n[2]}</p><div class="gear">${n[3].map(g=>{const r=BY[g[1]];const fa=g[1].startsWith('FA');return `<div class="g"><div class="pic">${g[3]||PIC[g[1]]||ART.grab}</div><div class="tx"><span class="kind">${fa?'居家改善':'輔具'}</span><h4>${g[0]}</h4><div class="why">${g[2]}</div><div class="lim">${limTxt(r)}</div>${est(r)}</div></div>`}).join('')}</div><p class="photo-note">金額是補助上限。照片與插圖為示意，實際款式以店內為準。</p>`};
$('needs').onclick=e=>{const b=e.target.closest('.need');if(b)showN(+b.dataset.i)};


/* ---------- calculator ---------- */
const ids=[['第三類<small>一般戶　自付 3 成</small>',.3],['第二類<small>自付 1 成</small>',.1],['第一類<small>低收、中低收　免自付</small>',0]];
let rate=.3;
$('idOpts').innerHTML=ids.map((d,i)=>`<button class="opt idb" data-i="${i}" aria-pressed="${i===0}">${d[0]}</button>`).join('');
$('idOpts').onclick=e=>{const b=e.target.closest('.opt');if(!b)return;rate=ids[+b.dataset.i][1];press($('idOpts'),b);calc()};
const opt=r=>`<option value="${r[0]}">${r[1]}（上限 ${fmt(r[2])}）</option>`;
$('itemSel').innerHTML=`<optgroup label="輔具">${E.filter(r=>r[2]>0).map(opt).join('')}</optgroup><optgroup label="居家改善">${F.map(opt).join('')}</optgroup>`;
$('itemSel').value='EH01';
const setPriceRange=()=>{const r=BY[$('itemSel').value];const max=Math.max(2000,Math.ceil(r[2]*1.6/1000)*1000);$('price').max=max;$('price').step=max>20000?500:100;$('price').value=Math.round(r[2]*1.25/100)*100};
$('itemSel').onchange=()=>{setPriceRange();calc()};
$('price').oninput=calc;
const REM=[40000,20000,5000];let rem=40000;
$('remOpts').innerHTML=REM.map((v,i)=>`<button class="opt" data-v="${v}" aria-pressed="${i===0}">${fmt(v)}${i===0?'<small style="display:block;font-weight:400;font-size:var(--font-size-sm)">還沒用過</small>':''}</button>`).join('');
$('remOpts').onclick=e=>{const b=e.target.closest('.opt');if(!b)return;rem=+b.dataset.v;press($('remOpts'),b);calc()};
function calc(){
  const r=BY[$('itemSel').value],P=+$('price').value,cap=r[2];
  const inCap=Math.min(P,cap),covered=Math.min(inCap,rem),ex=!!r[6],rr=ex?0:rate;
  const me=Math.floor(covered*rr),gov=covered-me,gapCap=P-inCap,gapQ=inCap-covered,gap=gapCap+gapQ,you=me+gap;
  const pc=x=>x/P*100;
  $('priceTxt').textContent=fmt(P)+' 元';$('vP').textContent=fmt(P);
  const lab=(t,v,w,cls,min)=>`<div class="${cls}" style="flex-basis:${w}%">${w>=min?t+'<b>'+fmt(v)+'</b>':(w>=7?'<b>'+fmt(v)+'</b>':'')}</div>`;
  $('topRow').innerHTML=(gov?lab('政府付',gov,pc(gov),'c-gov',16):'')+(you?lab('你付',you,pc(you),'c-you',16):'');
  const seg=(t,w,cls)=>w>0?`<div class="${cls}" style="flex-basis:${w}%">${w>=14?t:''}</div>`:'';
  $('bar2').innerHTML=seg('政府',pc(gov),'s-gov')+seg(ex?'':(pc(me)>=24?'自付 '+Math.round(rr*10)+' 成':'自付'),pc(me),'s-me')+seg(pc(gap)>=26&&!(gapCap&&gapQ)?(gapQ?'額度不夠':'超過上限'):'超過',pc(gap),'s-gap');
  $('botRow').innerHTML=(covered?lab('從額度扣',covered,pc(covered),'c-q',18):'')+(gap?lab('不扣額度',gap,pc(gap),'c-noq',18):'');
  const st=[];
  st.push(`這項補助上限 <b>${fmt(cap)}</b> 元，售價 <b>${fmt(P)}</b> 元${gapCap?`，<span class="k s-gap"></span>超過的 <b>${fmt(gapCap)}</b> 元自己付`:'，沒有超過上限'}。`);
  if(gapQ) st.push(`額度只剩 <b>${fmt(rem)}</b> 元，<span class="k s-gap"></span>不夠的 <b>${fmt(gapQ)}</b> 元也要自己付。`);
  st.push(ex?`補助的 <b>${fmt(covered)}</b> 元：這項<b>免自付</b>，<span class="k s-gov"></span>全部由政府付。`:`補助的 <b>${fmt(covered)}</b> 元裡，<span class="k s-me"></span>你付 ${Math.round(rr*10)} 成 <b>${fmt(me)}</b> 元，<span class="k s-gov"></span>政府付 <b>${fmt(gov)}</b> 元。`);
  st.push(`<span>你總共付 ${gap&&me?`${fmt(me)} ＋ ${fmt(gap)} ＝ `:''}<b style="color:var(--text-accent)">${fmt(you)} 元</b></span>`);
  $('csteps').innerHTML=st.map((t,i)=>`<li class="${i===st.length-1?'sum':''}"><span>${t}</span></li>`).join('');
  const after=rem-covered;
  $('qBefore').style.width=rem/40000*100+'%';$('qB').textContent=fmt(rem)+' 元';
  $('qAfter').style.width=after/40000*100+'%';$('qUsed').style.width=covered/40000*100+'%';$('qA').textContent=fmt(after)+' 元';
  let n=`額度扣的是「政府付＋你的自付額」共 <b>${fmt(covered)}</b> 元，超過的部分不扣額度。`;
  if(r[0].startsWith('FA')) n+=' 居家改善在第二組（6萬）最多只能用 <b>2 萬</b>。';
  else if(!G2.includes(r[0])) n+=' 選第二組（6萬）的人<b>不能</b>用來買這項。';
  $('calcNote').innerHTML=n;
}
setPriceRange();calc();showN(0);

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
 const rs=E.filter(r=>(cat==='全部'||r[5]===cat)&&(!q||r[1].includes(q)||r[0].toLowerCase().includes(q.toLowerCase())||r[5].includes(q)));
 $('items').innerHTML=rs.length?rs.map(r=>`<div class="item">${PIC[r[0]]&&PIC[r[0]].startsWith('<img')?PIC[r[0]].replace('<img','<img class="th"'):''}<div class="c">${r[0]}</div><h3>${r[1]}</h3><div class="p">${r[2]?`<span>買 <b>${fmt(r[2])}</b></span>`:''}${r[3]?`<span>租 <b>${fmt(r[3])}</b>／${r[0]==='EH04'?'趟':'月'}</span>`:''}</div>${r[4]?`<div style="font-size:var(--font-size-base);color:var(--text-sub)">${r[4]} 年內不能再申請</div>`:''}${r[6]?'<span class="tag">免自付額</span>':''}${G2.includes(r[0])?'<span class="tag">兩組都能用</span>':''}</div>`).join(''):'<p class="empty">找不到，換個字試試，或直接問店員。</p>';
}
list();
/* ---------- views ---------- */
const VIEWS=['home','apply','items','after'];
function route(){let v=location.hash.slice(1);if(!VIEWS.includes(v))v='home';
 document.querySelectorAll('div[data-v]').forEach(m=>m.hidden=m.dataset.v!==v);
 window.scrollTo(0,0);}
window.addEventListener('hashchange',route);route();
}
