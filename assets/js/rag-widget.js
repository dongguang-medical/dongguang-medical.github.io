(function(){function e(e){let t=`message`,n=[];for(let r of e.split(/\r?\n/))r.startsWith(`event:`)?t=r.slice(6).trim():r.startsWith(`data:`)&&n.push(r.slice(5).replace(/^ /,``));return n.length?{event:t,data:n.join(`
`)}:null}async function*t(t){let n=t.getReader(),r=new TextDecoder,i=``;for(;;){let{value:t,done:a}=await n.read();i+=a?r.decode():r.decode(t,{stream:!0});let o=i.split(/\r?\n\r?\n/);i=a?``:o.pop()??``;for(let t of o){let n=e(t);n&&(yield n)}if(a)return}}function n(e){return e===429?`您問得有點快，請等一分鐘後再試。`:e===422?`問題太長或格式不對，請精簡到 500 字以內再試。`:`抱歉，問答服務暫時無法使用，請稍後再試。`}async function r(e,r,i,a){let o;try{o=await fetch(`${e.replace(/\/$/,``)}/api/chat`,{method:`POST`,headers:{"Content-Type":`application/json`},body:JSON.stringify({messages:r}),signal:a})}catch{return{citations:[],error:`連不上問答服務，請檢查網路後再試。`}}if(!o.ok||!o.body)return{citations:[],error:n(o.status)};for await(let e of t(o.body)){let t=JSON.parse(e.data);if(e.event===`token`)i.onToken(t.text);else if(e.event===`done`)return{citations:t.citations??[],suggestions:t.suggestions??[],limited:t.limited};else if(e.event===`error`)return{citations:[],error:t.message}}return{citations:[],error:`連線中斷，回答可能不完整，請再問一次。`}}function i(e,t={}){let n=window.gtag;if(typeof n==`function`)try{n(`event`,e,t)}catch{}}function a(e){return e.replace(/&/g,`&amp;`).replace(/</g,`&lt;`).replace(/>/g,`&gt;`).replace(/"/g,`&quot;`).replace(/'/g,`&#39;`)}function o(e){return e.replace(/\*\*(.+?)\*\*/g,`<strong>$1</strong>`).replace(/https?:\/\/[^\s<>「」（）()，。、]+/g,e=>`<a href="${e}" target="_blank" rel="noopener noreferrer">${e}</a>`)}function s(e){return/^\s*\|.*\|\s*$/.test(e)}function c(e){return e.trim().replace(/^\||\|$/g,``).split(`|`).map(e=>e.trim())}function l(e){let t=a(e).split(`
`),n=[],r=null,i=()=>{r&&n.push(`</${r}>`),r=null};for(let e=0;e<t.length;e++){let a=t[e],l=a.match(/^\s*[-*]\s+(.*)$/),u=a.match(/^\s*\d+[.、]\s*(.*)$/);if(s(a)&&e+1<t.length&&/^\s*\|[\s|:-]+\|\s*$/.test(t[e+1])){i();let r=c(a).map(e=>`<th>${o(e)}</th>`).join(``),l=[];for(e+=2;e<t.length&&s(t[e]);)l.push(`<tr>${c(t[e]).map(e=>`<td>${o(e)}</td>`).join(``)}</tr>`),e++;e--,n.push(`<div class="table"><table><thead><tr>${r}</tr></thead><tbody>${l.join(``)}</tbody></table></div>`)}else if(l||u){let e=l?`ul`:`ol`;r!==e&&(i(),n.push(`<${e}>`),r=e),n.push(`<li>${o((l??u)[1])}</li>`)}else a.trim()===``?i():(i(),n.push(`<p>${o(a)}</p>`))}return i(),n.join(``)}var u=/^\s*(?:#{1,6}\s*)?(?:\*\*)?\s*出處\s*(?:\*\*)?\s*[:：]?/,d=/^\s*(?:[-*+]|\d+[.)])\s/;function f(e){let t=e.split(`
`),n=-1;for(let e=t.length-1;e>=0;e--)if(u.test(t[e])){n=e;break}if(n===-1)return e;let r=n+1;for(;r<t.length;){let e=t[r];if(e.trim()===``){let e=t.slice(r+1).find(e=>e.trim()!==``);if(e===void 0||!d.test(e))break}else if(!d.test(e)&&!/^\s{2,}\S/.test(e))break;r++}return[...t.slice(0,n),...t.slice(r)].join(`
`).replace(/\n{3,}/g,`

`).trim()}function p(e){let t=e.indexOf(`【相關提問】`);if(t!==-1)return e.slice(0,t).trimEnd();for(let t=5;t>0;t--)if(e.endsWith(`【相關提問】`.slice(0,t)))return e.slice(0,-t);return e}var m=`(max-width: 640px)`,h=`tac-pos`,g=`tac-hidden`;function _(e){try{return sessionStorage.getItem(e)}catch{return null}}function v(e,t){try{sessionStorage.setItem(e,t)}catch{}}var y=[`電動輪椅最多補助多少？`,`買輔具前要先申請嗎？`,`長照租輪椅要自付多少？`],b=[`例如：助聽器補助怎麼申請？`,`例如：輔具多久可以再申請一次？`,`例如：申請補助要準備哪些文件？`],x=`<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 5.5A2.5 2.5 0 0 1 6.5 3h11A2.5 2.5 0 0 1 20 5.5v8a2.5 2.5 0 0 1-2.5 2.5H10l-4.2 3.4c-.5.4-1.3 0-1.3-.6V16A2.5 2.5 0 0 1 4 13.5z" fill="currentColor"/></svg>`,S=`<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>`,C=`<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14 4h6v6M10 20H4v-6M20 4l-6.5 6.5M4 20l6.5-6.5" stroke="currentColor" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>`,w=`<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 4l-6 6M14 5v5h5M4 20l6-6M10 19v-5H5" stroke="currentColor" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>`,T=`<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12l15-7-5 15-2.5-6.5z" fill="currentColor"/></svg>`,E=`
:host {
  /* 配色取自東光網站 assets/css/design-system.css（暖橘品牌色、米白底）。
     網站沒有深色模式，懸浮球也固定用淺色，才不會跟網站不搭 */
  --tac-accent: #E8681A;       /* --color-primary：懸浮球、標題列、送出鈕 */
  --tac-accent-ink: #ffffff;
  --tac-accent-text: #C25007;  /* --color-primary-dark：白底上的連結與按鈕文字，對比較足 */
  --tac-bg: #ffffff;           /* --color-surface */
  --tac-surface: #FCF8F2;      /* --color-bg */
  --tac-ink: #33200F;          /* --color-text-primary */
  --tac-muted: #8A6A50;        /* --color-text-secondary */
  --tac-line: #F0DCC6;         /* --color-border */
  --tac-user: #FEF0E4;         /* --color-primary-pale */
  --tac-font: "Noto Sans TC", "Microsoft JhengHei", "PingFang TC", system-ui, sans-serif;

  /* 外觀參數。以下全部是預設值：嵌入的網站可以在自己的 CSS 對 tainan-aid-chat 標籤
     設定同名變數覆蓋（外層網站的設定優先於這裡），不用改這支程式。
     標 (px) 的會被程式拿去計算位置，只能用 px */
  --tac-label: "補助問題問小幫手";    /* 電腦版文字按鈕上的字（要加引號） */
  --tac-font-size: 15px;            /* 對話框內文字大小 */
  --tac-pill-height: 50px;          /* 電腦版文字按鈕高度 */
  --tac-ball-size: 56px;            /* 電腦版縮成圓球時的直徑 */
  --tac-ball-size-mobile: 46px;     /* 手機版圓球直徑 */
  --tac-ball-right: 20px;           /* 按鈕預設離視窗右邊 */
  --tac-ball-bottom: 20px;          /* 按鈕預設離視窗下邊 */
  --tac-ball-shadow: 0 6px 20px rgba(0,0,0,.22);
  --tac-edge: 12px;                 /* (px) 拖曳時按鈕離視窗邊緣至少留多少 */
  --tac-drawer-width: 420px;        /* 側邊面板寬度（手機上自動佔滿） */
  --tac-drawer-expanded-width: 760px; /* 按放大鈕後的面板寬度 */
  --tac-panel-shadow: 0 0 40px rgba(0,0,0,.22);
  --tac-scrim: rgba(51,32,15,.28);  /* 面板打開時後面網頁蓋上的半透明顏色 */
  --tac-z: 2147483000;              /* 疊放順序，網站有東西蓋住按鈕時調大 */
  all: initial;
}
/* 字型與文字顏色設在內層：網站的樣式選不到 Shadow DOM 裡的元素，只會透過繼承影響外層標籤 */
.dock, .panel { font-family: var(--tac-font); color: var(--tac-ink); }
* { box-sizing: border-box; }
button { font: inherit; cursor: pointer; }
button:focus-visible, a:focus-visible {
  outline: 3px solid var(--tac-accent-text); outline-offset: 2px;
}

/* dock 是開啟按鈕加上旁邊的隱藏鈕，拖曳時整組一起移動。
   平常是圓球；加上 .wide 變成有字的膠囊按鈕（電腦版、而且沒擋到頁面上的東西時） */
.dock {
  --size: var(--tac-ball-size);
  position: fixed; right: var(--tac-ball-right); bottom: var(--tac-ball-bottom); z-index: var(--tac-z);
}
.dock.open { visibility: hidden; }  /* 面板打開時面板就是焦點，按鈕先藏起來 */
.ball {
  width: var(--size); height: var(--size); padding: 0; border-radius: 50%; border: 0;
  background: var(--tac-accent); color: var(--tac-accent-ink);
  box-shadow: var(--tac-ball-shadow);
  display: flex; align-items: center; justify-content: center; gap: 8px;
  touch-action: none; /* 手機上按住拖曳時不要捲動頁面 */
  white-space: nowrap;
}
.ball svg { width: calc(var(--size) * .46); height: calc(var(--size) * .46); flex: none; pointer-events: none; }
.ball .label { display: none; font-size: 15px; font-weight: 700; line-height: 1; pointer-events: none; }
.ball .label::after { content: var(--tac-label); }
.dock.wide .ball { width: auto; height: var(--tac-pill-height); padding: 0 20px 0 16px; border-radius: 999px; }
.dock.wide .ball svg { width: 22px; height: 22px; }
.dock.wide .label { display: block; }
.ball:hover { filter: brightness(1.08); }
.dock.dragging .ball { cursor: grabbing; filter: brightness(1.08); }
/* 角落的小叉叉：不需要小幫手的人可以把它隱藏 */
.dismiss {
  position: absolute; top: -7px; left: -7px; width: 22px; height: 22px; padding: 0;
  border-radius: 50%; border: 1px solid var(--tac-line); background: var(--tac-bg); color: var(--tac-muted);
  box-shadow: 0 2px 6px rgba(0,0,0,.18); display: grid; place-items: center;
}
.dock.at-left .dismiss { left: auto; right: -7px; }
.dismiss svg { width: 13px; height: 13px; }
.dismiss:hover { color: var(--tac-ink); }
/* 有滑鼠的裝置平常先藏起來，移到按鈕上才出現；手機沒有 hover，一直顯示 */
@media (hover: hover) {
  .dismiss { opacity: 0; transition: opacity .15s; }
  .dock:hover .dismiss, .dismiss:focus-visible { opacity: 1; }
}
.dock.dragging .dismiss { opacity: 0; }

/* 側邊面板：從按鈕所在的那一側滑出，和視窗一樣高 */
.scrim { position: fixed; inset: 0; z-index: var(--tac-z); background: var(--tac-scrim); }
.scrim[hidden] { display: none; }
.panel {
  position: fixed; top: 0; bottom: 0; right: 0; z-index: var(--tac-z);
  width: min(var(--tac-drawer-width), 100vw);
  background: var(--tac-bg); border-left: 1px solid var(--tac-line);
  box-shadow: var(--tac-panel-shadow);
  display: flex; flex-direction: column; overflow: hidden;
  font-size: var(--tac-font-size); line-height: 1.65;
  animation: tac-in-right .22s ease-out;
}
.panel.at-left { right: auto; left: 0; border-left: 0; border-right: 1px solid var(--tac-line); animation-name: tac-in-left; }
.panel.expanded { width: min(var(--tac-drawer-expanded-width), 100vw); }
.panel[hidden] { display: none; }
@keyframes tac-in-right { from { transform: translateX(40px); opacity: .3; } }
@keyframes tac-in-left { from { transform: translateX(-40px); opacity: .3; } }

header {
  display: flex; align-items: center; gap: 10px; padding: 12px 12px 12px 16px;
  background: var(--tac-accent); color: var(--tac-accent-ink);
}
header h2 { flex: 1; min-width: 0; margin: 0; font-size: 16px; font-weight: 700; line-height: 1.3; }
.close, .expand { border: 0; background: transparent; color: inherit; width: 36px; height: 36px; border-radius: 8px; display: grid; place-items: center; }
.close svg { width: 20px; height: 20px; }
.expand svg { width: 18px; height: 18px; }
.close:hover, .expand:hover { background: rgba(255,255,255,.15); }

.log { flex: 1; overflow-y: auto; padding: 14px; display: flex; flex-direction: column; gap: 12px; background: var(--tac-surface); }
.msg { max-width: 92%; padding: 10px 12px; border-radius: 12px; overflow-wrap: anywhere; }
.msg.user { align-self: flex-end; background: var(--tac-user); border-bottom-right-radius: 4px; white-space: pre-wrap; }
.msg.bot { align-self: flex-start; background: var(--tac-bg); border: 1px solid var(--tac-line); border-bottom-left-radius: 4px; }
.msg.bot p { margin: 0 0 6px; }
.msg.bot p:last-child { margin-bottom: 0; }
.msg.bot ul, .msg.bot ol { margin: 4px 0 8px; padding-left: 20px; }
.msg.bot a { color: var(--tac-accent-text); }
.msg.bot .table { overflow-x: auto; margin: 6px 0; }
.msg.bot table { border-collapse: collapse; font-size: 13.5px; }
.msg.bot th, .msg.bot td { border: 1px solid var(--tac-line); padding: 4px 8px; text-align: left; }
.msg.error { align-self: stretch; background: transparent; border: 1px dashed var(--tac-muted); color: var(--tac-muted); font-size: 14px; }

.sources { margin-top: 8px; padding-top: 8px; border-top: 1px dashed var(--tac-line); font-size: 13px; }
.sources b { display: block; color: var(--tac-muted); font-weight: 500; margin-bottom: 2px; }
.sources ul { margin: 0; padding-left: 18px; }

.typing { display: inline-flex; gap: 4px; padding: 4px 0; }
.typing i { width: 7px; height: 7px; border-radius: 50%; background: var(--tac-muted); animation: blink 1.2s infinite both; }
.typing i:nth-child(2) { animation-delay: .2s; } .typing i:nth-child(3) { animation-delay: .4s; }
@keyframes blink { 0%, 80%, 100% { opacity: .25; } 40% { opacity: 1; } }

.chips { display: flex; flex-wrap: wrap; gap: 8px; }
.sources + .chips, .msg.bot > .chips { margin-top: 10px; }
/* 圓角用固定值而不是 999px：單行時看起來一樣是膠囊，問題太長換成兩行時才不會變成橢圓 */
.chip { border: 1px solid var(--tac-accent); color: var(--tac-accent-text); background: var(--tac-bg); border-radius: 16px; padding: 5px 12px; font-size: 13.5px; line-height: 1.45; text-align: left; }
.chip:hover { background: var(--tac-user); }

form { display: flex; gap: 8px; align-items: flex-end; padding: 10px 12px 6px; border-top: 1px solid var(--tac-line); background: var(--tac-bg); }
textarea {
  flex: 1; min-width: 0; resize: none; font: inherit; color: inherit; background: var(--tac-surface);
  border: 1px solid var(--tac-line); border-radius: 10px; padding: 8px 10px; max-height: 120px; line-height: 1.5;
  overflow-y: hidden; /* 高度會跟著內容長；只有超過 max-height 才出現捲軸，見 onInput */
}
/* 點進輸入框時只把框線換成品牌橘，不加外圈 */
textarea:focus { outline: none; border-color: var(--tac-accent); }
/* 範例提問用淡色，只是提示可以問什麼，不搶回答的視線 */
textarea::placeholder { color: var(--tac-muted); opacity: .6; }
.send { flex: none; width: 42px; height: 42px; border: 0; border-radius: 10px; background: var(--tac-accent); color: var(--tac-accent-ink); display: grid; place-items: center; }
.send svg { width: 20px; height: 20px; }
.send:disabled { opacity: .4; cursor: default; }
.foot { padding: 0 12px 10px; font-size: 11.5px; color: var(--tac-muted); background: var(--tac-bg); }

@media ${m} {
  .dock { --size: var(--tac-ball-size-mobile); }
  .expand { display: none; }
  .panel { border: 0; }
}
@media (prefers-reduced-motion: reduce) { .typing i { animation: none; opacity: .6; } .panel { animation: none; } }
`,D=class extends HTMLElement{constructor(){super(),this.messages=[],this.asked=0,this.busy=!1,this.expanded=!1,this.pos=null,this.drag=null,this.justDragged=!1,this.checkTimer=0,this.root=this.attachShadow({mode:`open`})}get api(){return this.getAttribute(`api`)??``}connectedCallback(){if(this.els)return;this.root.innerHTML=`
      <style>${E}</style>
      <div class="dock">
        <button class="ball" type="button" aria-label="開啟輔具補助問答" aria-expanded="false" title="點一下開啟，按住可以拖曳移動">${x}<span class="label"></span></button>
        <button class="dismiss" type="button" aria-label="隱藏輔具補助小幫手" title="隱藏小幫手">${S}</button>
      </div>
      <div class="scrim" hidden></div>
      <section class="panel" role="dialog" aria-label="輔具補助問答" hidden>
        <header>
          <h2>臺南輔具補助小幫手</h2>
          <button class="expand" type="button" aria-label="放大對話框" title="放大">${C}</button>
          <button class="close" type="button" aria-label="關閉">${S}</button>
        </header>
        <div class="log" aria-live="polite"></div>
        <form>
          <textarea id="tac-input" rows="1" maxlength="500" aria-label="輸入問題" placeholder="${b[0]}"></textarea>
          <button class="send" type="submit" aria-label="送出" disabled>${T}</button>
        </form>
        <div class="foot">回答僅供參考，以臺南市政府社會局核定為準。</div>
      </section>`;let e=e=>this.root.querySelector(e);this.els={dock:e(`.dock`),ball:e(`.ball`),panel:e(`.panel`),scrim:e(`.scrim`),log:e(`.log`),form:e(`form`),input:e(`textarea`),send:e(`.send`),expand:e(`.expand`)},_(g)===`1`&&(this.style.display=`none`),this.restorePosition(),this.els.ball.addEventListener(`click`,()=>{this.justDragged||this.toggle()}),this.els.ball.addEventListener(`pointerdown`,e=>this.onDragStart(e)),window.addEventListener(`pointermove`,e=>this.onDragMove(e)),window.addEventListener(`pointerup`,e=>this.onDragEnd(e)),window.addEventListener(`pointercancel`,e=>this.onDragEnd(e)),e(`.dismiss`).addEventListener(`click`,()=>this.dismiss()),this.els.expand.addEventListener(`click`,()=>this.setExpanded(!this.expanded)),e(`.close`).addEventListener(`click`,()=>this.toggle(!1)),this.els.scrim.addEventListener(`click`,()=>this.toggle(!1,!1)),window.addEventListener(`resize`,()=>{this.pos&&this.setPos(this.pos),this.scheduleShapeCheck()}),window.addEventListener(`scroll`,()=>this.scheduleShapeCheck(),{capture:!0,passive:!0}),window.addEventListener(`load`,()=>this.scheduleShapeCheck()),typeof ResizeObserver==`function`&&new ResizeObserver(()=>this.scheduleShapeCheck()).observe(document.documentElement),this.els.panel.addEventListener(`keydown`,e=>{e.key===`Escape`&&this.toggle(!1)}),this.els.input.addEventListener(`input`,()=>this.onInput()),this.els.input.addEventListener(`keydown`,e=>{e.key===`Enter`&&!e.shiftKey&&!e.isComposing&&(e.preventDefault(),this.els.form.requestSubmit())}),this.els.form.addEventListener(`submit`,e=>{e.preventDefault(),this.ask(this.els.input.value)}),document.addEventListener(`pointerdown`,e=>{!this.els.panel.hidden&&!e.composedPath().includes(this)&&this.toggle(!1,!1)}),this.els.log.addEventListener(`click`,e=>{e.target.closest?.(`.sources a`)&&i(`aid_chat_source_click`)}),this.showWelcome(),this.updateShape()}toggle(e=this.els.panel.hidden===!0,t=!0){e&&this.els.panel.hidden&&i(`aid_chat_open`),this.els.panel.hidden=!e,this.els.scrim.hidden=!e,this.els.dock.classList.toggle(`open`,e),this.els.ball.setAttribute(`aria-expanded`,String(e)),this.els.ball.setAttribute(`aria-label`,e?`關閉輔具補助問答`:`開啟輔具補助問答`),e?this.els.input.focus():(this.updateShape(),t&&this.els.ball.focus())}dismiss(){i(`aid_chat_dismiss`),this.toggle(!1,!1),this.style.display=`none`,v(g,`1`)}setExpanded(e){this.expanded=e,this.els.panel.classList.toggle(`expanded`,e),this.els.expand.innerHTML=e?w:C,this.els.expand.setAttribute(`aria-label`,e?`縮小對話框`:`放大對話框`),this.els.expand.title=e?`縮小`:`放大`,this.scrollToEnd()}isMobile(){return typeof window.matchMedia==`function`?window.matchMedia(m).matches:window.innerWidth<=640}scheduleShapeCheck(){this.checkTimer||(this.checkTimer=window.setTimeout(()=>{this.checkTimer=0,this.updateShape()},120))}updateShape(){let{dock:e,panel:t}=this.els;if(!t.hidden||this.drag?.moved)return;if(this.isMobile()){e.classList.remove(`wide`);return}let n=e.classList.contains(`wide`);e.classList.add(`wide`);let r=this.els.ball.getBoundingClientRect();e.classList.toggle(`wide`,!this.covers(r)),n!==e.classList.contains(`wide`)&&this.clampToViewport()}covers(e){if(typeof document.elementsFromPoint!=`function`)return!1;let t=e.left-4,n=e.right+4,r=e.top-4,i=e.bottom+4;for(let e=r;e<=i;e+=8)for(let r=t;r<=n;r+=8)if(this.contentAt(r,e))return!0;return!1}contentAt(e,t){let n=document.elementsFromPoint(e,t).find(e=>e!==this);if(!n||n===document.documentElement||n===document.body)return!1;if(n.closest(`a,button,input,select,textarea,label,img,svg,video,canvas,iframe,picture,[role=button]`))return!0;for(let r of Array.from(n.childNodes)){if(r.nodeType!==Node.TEXT_NODE||!r.textContent?.trim())continue;let n=document.createRange();n.selectNodeContents(r);for(let r of Array.from(n.getClientRects?.()??[]))if(e>=r.left&&e<=r.right&&t>=r.top&&t<=r.bottom)return!0}return!1}cssPx(e,t){let n=parseFloat(getComputedStyle(this).getPropertyValue(e));return Number.isFinite(n)?n:t}restorePosition(){let e=_(h);if(e)try{let t=JSON.parse(e);(t.side===`left`||t.side===`right`)&&typeof t.x==`number`&&typeof t.bottom==`number`&&this.setPos(t)}catch{}}setPos(e){let{dock:t,panel:n}=this.els,r=this.cssPx(`--tac-edge`,12),i=t.offsetWidth||56,a=t.offsetHeight||56,o=(e,t,n)=>Math.max(r,Math.min(e,n-t-r));this.pos={side:e.side,x:o(e.x,i,window.innerWidth),bottom:o(e.bottom,a,window.innerHeight)};let s=t.style;s.left=e.side===`left`?`${this.pos.x}px`:`auto`,s.right=e.side===`right`?`${this.pos.x}px`:`auto`,s.bottom=`${this.pos.bottom}px`,t.classList.toggle(`at-left`,e.side===`left`),n.classList.toggle(`at-left`,e.side===`left`)}clampToViewport(){this.pos&&this.setPos(this.pos)}onDragStart(e){e.button===0&&(this.drag={id:e.pointerId,x:e.clientX,y:e.clientY,moved:!1})}onDragMove(e){let t=this.drag;if(!t||t.id!==e.pointerId)return;if(!t.moved){if(Math.hypot(e.clientX-t.x,e.clientY-t.y)<6)return;t.moved=!0,this.els.dock.classList.remove(`wide`),this.els.dock.classList.add(`dragging`)}let n=this.els.dock.offsetWidth||56,r=e.clientX-n/2,i=e.clientY-n/2,a=e.clientX<window.innerWidth/2?`left`:`right`;this.setPos({side:a,x:a===`left`?r:window.innerWidth-r-n,bottom:window.innerHeight-i-n})}onDragEnd(e){let t=this.drag;t&&t.id===e.pointerId&&(this.drag=null,t.moved&&(this.els.dock.classList.remove(`dragging`),this.pos&&v(h,JSON.stringify(this.pos)),this.updateShape(),this.justDragged=!0,setTimeout(()=>{this.justDragged=!1},0)))}onInput(){let{input:e,send:t}=this.els;e.style.height=`auto`;let n=e.offsetHeight-e.clientHeight,r=parseFloat(getComputedStyle(e).maxHeight)||1/0,i=e.scrollHeight+n;e.style.height=`${Math.min(i,r)}px`,e.style.overflowY=i>r?`auto`:`hidden`;let a=e.value.trim().length;t.disabled=this.busy||a===0}showWelcome(){let e=this.addBubble(`bot`);e.innerHTML=`<p>您好！我可以回答<strong>臺南市輔具補助</strong>的問題，包含身障輔具、醫療輔具和長照輔具的補助金額、申請資格、流程和文件。回答會附上法規出處。</p>
      <p>請不要輸入身分證字號、電話等個人資料。</p>
      ${this.chipsHtml(y)}`,e.querySelectorAll(`.chip`).forEach(e=>e.addEventListener(`click`,()=>void this.ask(e.textContent??``,`starter`)))}addBubble(e){let t=document.createElement(`div`);return t.className=`msg ${e}`,this.els.log.append(t),this.scrollToEnd(),t}scrollToEnd(){this.els.log.scrollTop=this.els.log.scrollHeight}setBusy(e){this.busy=e,this.els.input.disabled=e,this.onInput()}async ask(e,t=`typed`){let n=e.trim().slice(0,500);if(!n||this.busy)return;if(!this.api){this.addBubble(`error`).textContent=`尚未設定問答服務網址（data-api）。`;return}t===`starter`&&i(`aid_chat_starter_click`),t===`suggestion`&&i(`aid_chat_suggestion_click`),i(`aid_chat_question`),this.els.input.value=``,this.els.input.placeholder=b[++this.asked%b.length],this.addBubble(`user`).textContent=n;let a=this.addBubble(`bot`);a.innerHTML=`<span class="typing" aria-label="正在回答"><i></i><i></i><i></i></span>`,this.setBusy(!0);let o=this.messages.slice(-19),s=``,c=await r(this.api,[...o,{role:`user`,content:n}],{onToken:e=>{s+=e,a.innerHTML=l(p(s)),this.scrollToEnd()}});if(c.error)i(`aid_chat_error`),s||a.remove(),this.addBubble(`error`).textContent=c.error;else{let e=p(s),t=this.sourcesHtml(c.citations);a.innerHTML=l(t?f(e):e)+t+this.chipsHtml(c.suggestions??[]),a.querySelectorAll(`.chip`).forEach(e=>e.addEventListener(`click`,()=>void this.ask(e.textContent??``,`suggestion`))),c.limited||this.messages.push({role:`user`,content:n},{role:`assistant`,content:e})}this.setBusy(!1),this.scrollToEnd(),this.els.input.focus()}chipsHtml(e){return e.length?`<div class="chips">${e.map(e=>`<button type="button" class="chip">${a(e)}</button>`).join(``)}</div>`:``}sourcesHtml(e){let t=e.filter(e=>/^https?:\/\//.test(e.url));return t.length?`<div class="sources"><b>出處</b><ul>${t.map(e=>`<li><a href="${a(e.url)}" target="_blank" rel="noopener noreferrer">${a(e.title)}</a></li>`).join(``)}</ul></div>`:``}},O=`tainan-aid-chat`;customElements.get(O)||customElements.define(O,D);var k=document.currentScript?.dataset.api;function A(){if(!k||document.querySelector(O))return;let e=document.createElement(O);e.setAttribute(`api`,k),document.body.append(e)}document.readyState===`loading`?document.addEventListener(`DOMContentLoaded`,A):A()})();