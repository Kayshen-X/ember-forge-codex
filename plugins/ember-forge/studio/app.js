'use strict';
const $=id=>document.getElementById(id);
const escape=value=>String(value??'').replace(/[&<>"']/g,x=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[x]));
const paths={
 help:"M12 22a10 10 0 110-20 10 10 0 010 20ZM9 9a3 3 0 116 0c0 2-3 2-3 5m0 3v.1",
 plus:"M5 12h14M12 5v14",right:"m9 5 7 7-7 7",left:"m15 5-7 7 7 7",down:"m5 9 7 7 7-7",
 up:"M6 18 18 6M7 6h11v11",close:"M6 6l12 12M6 18 18 6",play:"M6 4v16l14-8z",
 folder:"M3 19V5h7l2 3h9v11zM4 11h16",open:"M4 13h15m-6-6 6 6-6 6",
 test:"M10 3H4v18h16V9l-6-6h-4Zm4 0v6h6M8 14l3 3 5-5",
 capture:"M3 8V4h4m10 0h4v4m0 8v4h-4M3 16v4h4M12 16a4 4 0 100-8 4 4 0 000 8Z",
 eye:"M2 12Q12 -4 22 12Q12 28 2 12ZM12 15a3 3 0 100-6 3 3 0 000 6Z",
 zoom:"M4 9V4h5m6 0h5v5M9 20H4v-5m11 5h5v-5",
 copy:"M8 8h12v13H8zM4 16V3h12",save:"M12 3v12m-5-5 5 5 5-5M4 16v4h16v-4",
 story:"M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5q-5-2-10 1v14",
 art:"M3 4h18v16H3zM3 17l5-5 4 4 3-4 6 6M16 9a1 1 0 1 0 0-2 1 1 0 0 0 0 2Z",
 keyboard:"M2 5h20v14H2zM6 9h1m4 0h1m4 0h1M6 12h1m4 0h1m4 0h1M8 15h8",
 layers:"m2 7 10-5 10 5-10 5L2 7Zm0 5 10 5 10-5M2 17l10 5 10-5",
 bolt:"M13 2 4 14h7l-1 8 10-13h-7l0-7Z",check:"m4 12 5 5L20 6"
};
function icon(name){return `<svg aria-hidden="true" viewBox="0 0 24 24" fill="${name==='play'?'currentColor':'none'}" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.7"><path d="${paths[name]}"/></svg>`}
const skills=[
 ['prototype','layers','','可玩原型与关卡','从第一场战斗、主动选门到角色成长。','在新目录做一款有自己美术身份的横版冒险。清场后让我走到两扇门前主动选路，两条路都要能实际通关。'],
 ['combat','bolt','rose','战斗与平衡','排查无限闪避、伤害异常和首领阶段。','检查闪避与技能在换装、叠加减冷却、暂停后能否绕过限制。调整后用同一批种子验证，并展示危险范围。'],
 ['presentation','art','mint','画面与打击感','检查 HUD、动画、技能、材质和声音。','按插件的视觉交付标准重做战斗底栏与预警。检查冷却叠加、贴边和长文本，实际运行，在两种分辨率交付同镜头改前改后的实机截图。'],
 ['story','story','purple','叙事与本地化','让选择推进剧情，校对字幕与字体。','打磨让玩家想跳过的开场，用一次有后果的操作埋下线索。检查跳过、回看和不同语言下的实际画面。'],
 ['release','test','blue','测试与交付','核对试玩与完整版的内容、归档和证据。','检查当前工程的试玩版与完整版边界，列出已实测平台、自动通关结果、视觉证据和仍未验证的项目。'],
 ['studio','capture','','可视化工作台','打开这套本地界面，试玩、取帧和验收。','打开余烬工坊的图形工作台，加载当前 Godot 工程。把本地可访问的链接发给我。']
];
const standards=['画面有焦点，角色与背景分明','文字清晰，布局无挤压遮挡','引导准确，状态可辨认','风格统一，无占位或调试内容'];
const guidance={
  gate:'看清两扇门的奖励、靠近后的交互提示和脚下路径。',keeper:'检查首领阶段、预警范围和安全方向。',cooldown:'重点看两个倒计时和按键之间的留白。',
  opening:'确认看得出主角、题材和第一步操作。',warning:'检查跟踪与锁定能否区分。',edge:'检查危险区移到底边时是否盖住提示。',
  lost:'失败提示和重来入口都应易读。',won:'检查结算和再次挑战的入口。',paused:'检查继续提示和遮罩。',main:'检查主场景的构图、可读性和第一步操作。'
};
let app,view='home',index=0,pending=false,noticeTimer,dirty=false;
const dlg=$('dialog'),token=document.querySelector('meta[name=ember]').content;
for(const el of document.querySelectorAll('[data-ico]'))el.innerHTML=icon(el.dataset.ico);
function notify(message){
 clearTimeout(noticeTimer);$('notice').hidden=false;$('notice').textContent=message;
 noticeTimer=setTimeout(()=>$('notice').hidden=true,3200);
}
function modal(title,content,wide=false){
 dlg.className=wide?'lightbox':'';
 dlg.innerHTML=`<div class="line"><h2 id="dialogTitle">${escape(title)}</h2><button class="icon" aria-label="关闭" data-open="close">${icon('close')}</button></div>${content}`;
 if(!dlg.open)dlg.showModal();
}
function dismiss(){dlg.close();dlg.textContent=''}
function row(svg,color,title,note,open){
 return `<button class="row" data-open="${open}"><span class="tile ${color}">${icon(svg)}</span><span>${title}<small>${note}</small></span>${icon('right')}</button>`;
}
function grade(scene){
 const f=scene.review?.flags||[];
 return !scene.url?'无截图':f.includes('fail')?'需返工':f.length===4&&f.every(x=>x==='pass')?'已通过':'待验收';
}
function status(scene){
 const g=grade(scene);return `<small class="${g==='已通过'?'pass':g==='需返工'?'fail':''}">${g}</small>`;
}
function thumb(s,i,short=false){
 return `<button class="shot" data-${s.url?'shot':'capture'}="${i}">
  <div class="thumb">${s.url?`<img src="${s.url}" alt="${s.name}的 Godot 截图"><span class="zoom">${icon('zoom')}</span>`:`<span class="muted small">${icon('capture')} 点击取帧</span>`}</div>
  <span class="cap">${s.name}${short?`<small>${s.url?s.width+' × '+s.height:'未取帧'}</small>`:status(s)}</span>
  ${short?'':`<span class="meta">${s.url?(s.date||'随附实机图')+'　'+s.width+' × '+s.height:'等待引擎生成画面'}</span>`}
 </button>`;
}
const reviewCount=()=>app.scenes.filter(s=>grade(s)==='已通过').length;
const footer=()=>`<div class="flex footer"><div class="flex">${icon('keyboard')}<span>WASD 移动　 J 灯鸣　 空格 闪避　 E 入门</span><button data-open="help" class="link">操作说明 ${icon('right')}</button></div><button data-open="info">工程信息 ${icon('up')}</button></div>`;
function dashboard(){
 const test=app.test;
 const note=test?(test.ok?(app.template?'6 / 6 组通关':'启动通过'):'未通过')+' · '+escape(test.date.slice(5,16)):(app.template?'3 组种子，验证两条路线':'检查主场景能否无窗口启动');
 return `<section class="hero ${app.template?'':'generic'}">
  <div class="land"></div><div class="fox"></div>
  <button class="switch" data-open="switch">${icon('folder')} 切换工程 ${icon('down')}</button>
  <div class="hero-copy"><div class="kicker">${app.key==='demo'?'内置样例':app.template?'我的原型':'本地工程'}</div>
  <h1 class="${app.project.length>6?'custom':''}">${escape(app.project)}</h1>
  <p>${app.template?'一盏灯，照两条归路。':escape(app.main||'Godot 4')}</p>
  <div class="buttons"><button class="primary" data-open="play">${icon('play')} 运行游戏</button>
  <button class="btn" data-open="new">${icon('plus')} 新建工程</button></div></div>
 </section>
 <div class="columns">
 <section class="section"><div class="line"><h2>实机画廊 <span class="count">${app.scenes.filter(s=>s.url).length}</span></h2>
 <button class="link" data-tab="gallery">查看全部 ${icon('open')}</button></div>
 <div class="grid three">${app.scenes.slice(0,3).map((s,i)=>thumb(s,i,true)).join('')}</div></section>
 <section class="section"><div class="line"><h2>开发工具</h2></div><div class="actions">
 ${row('test','mint',app.template?'通关测试':'启动检查',note,'test')}
 ${row('capture','blue','实机取帧','选择场景与分辨率','capture')}
 ${row('eye','purple','视觉验收',reviewCount()+' / '+app.scenes.length+' 张通过检查','review')}</div></section>
 </div>${app.template?footer():''}`;
}
function gallery(){
 return `<div class="line"><h1>实机画廊</h1><button class="primary" data-open="capture">${icon('capture')} 实机取帧</button></div>
 <p class="lead">${escape(app.project)}　·　${app.scenes.filter(s=>s.url).length} 张实机图　·　点击放大，用方向键切换</p>
 <div class="grid">${app.scenes.map((s,i)=>thumb(s,i)).join('')}</div>`;
}
function sceneSelect(){return `<select aria-label="选择场景" id="scene">${app.scenes.map((s,i)=>`<option value="${i}" ${index===i?'selected':''}>${s.name}</option>`).join('')}</select>`}
function review(){
 const scene=app.scenes[index],r=scene.review||{};
 return `<div class="line"><h1>视觉验收</h1><button class="btn" data-open="export">${icon('save')} 导出记录</button></div>
 <p class="lead">${escape(app.project)}　·　${reviewCount()} / ${app.scenes.length} 张通过　·　按当前截图记录，画面变化时重新检查。</p>
 <div class="review-grid"><div><div class="line">${sceneSelect()}<button class="btn" data-open="capture">${icon('capture')} 实机取帧</button></div>
 ${thumb(scene,index)}<p class="lead">${guidance[scene.case]}</p></div>
 <section class="sheet"><div class="line"><h3>画面检查</h3>${status(scene)}</div>
 ${scene.url?standards.map((line,i)=>`<div class="checkrow">${line}<span>${['pass','fail'].map((v,j)=>`<button class="${v}" data-mark="${v}" data-which="${i}" aria-pressed="${r.flags?.[i]===v}">${j?'返工':'通过'}</button>`).join('')}</span></div>`).join('')+`<label>修改意见<textarea rows="3" id="notes" maxlength="640" placeholder="记录具体位置和需要调整的细节">${escape(r.note)}</textarea></label><button class="primary full" data-open="save">${icon('check')} 保存验收</button>`:'<p class="muted">请先生成实机图，再评审画面。</p>'}
 </section></div>`;
}
function library(){
 return `<h1>技能库</h1><p class="lead">选择一个技能，复制可编辑的任务到 Codex 会话。</p>
 <section class="grid">${skills.map(([id,svg,color,title,note],i)=>`<button class="feature" data-skill="${i}"><div class="flex"><span class="tile ${color}">${icon(svg)}</span>${icon('up')}</div><h3>${title}</h3><p>${note}</p></button>`).join('')}</section>`;
}
function render(){
 const e=$('engine');
 e.innerHTML=(app.godot?'Godot '+escape(app.godot):'未连接引擎')+icon('down');e.classList.toggle('on',!!app.godot);
 for(const button of document.querySelectorAll('nav button'))button.setAttribute('aria-current',button.dataset.tab===view?'page':'false');
 $('view').innerHTML=({home:dashboard,gallery,review,skills:library})[view]();
 dirty=false;
}
function allowLeave(){return !dirty||window.confirm('还有未保存的验收修改，确定放弃？')}
function tab(value){if(!allowLeave())return;dismiss();view=value;render();window.scrollTo(0,0)}

async function run(cmd,params={}){
 if(pending)return;
 pending=true;
 const busy={test:'Godot 正在运行检查…',capture:'正在导入工程并渲染画面…',play:'正在启动游戏副本…',create:'正在创建工程…'};
 if(dlg.open)dismiss();
 if(busy[cmd]){$('busy').querySelector('strong').textContent=busy[cmd];$('busy').hidden=false}
 document.querySelector('main').inert=true;
 document.querySelector('header').inert=true;
 try{
   const res=await fetch('/api',{method:'POST',headers:{'Content-Type':'application/json','X-Ember':token},body:JSON.stringify({cmd,key:app?.key,...params})});
   const result=await res.json();
   if(!res.ok)throw Error(result.error);
   app=result;
   if(cmd==='create'||params.key){view='home';index=0}
   render();
   if(cmd==='test')testResult();
   if(cmd==='capture')lightbox(index);
   if(cmd==='play')notify('游戏已在独立窗口启动，退出后可回到工坊。');
   if(cmd==='create')modal('工程已创建',`<p>已切换到新工程。用 Godot 编辑器打开以下文件即可修改场景。</p><pre>${escape(app.path)}/project.godot</pre><div class="buttons"><button class="btn" data-open="close">完成</button><button class="primary" data-open="play">运行游戏</button></div>`);
   if(cmd==='review')notify('已保存这张实机图的验收记录。');
 }catch(e){
   if(cmd==='test'&&app){app.test={ok:false,error:e.message,date:''};render()}
   modal('操作未完成',`<p>${escape(e.message)}</p><div class="buttons"><button class="btn" data-open="close">关闭</button></div>`);
 }finally{
   $('busy').hidden=true;pending=false;document.querySelector('main').inert=false;document.querySelector('header').inert=false;
 }
}
function testResult(){
 const t=app.test;
 modal(app.template?'通关测试':'启动检查',`<p class="${t.ok?'pass':'fail'}">${t.ok?(app.template?'6 / 6 组通关，覆盖两条分支。':'无窗口启动 120 帧，未检出运行错误。'):escape(t.error)}</p>
 ${(t.samples||[]).map(s=>`<div class="checkrow">种子 ${escape(s.seed)}　·　${s.route?'清泉':'烬火'}<small>${Number(s.time).toFixed(2)} 秒　余血 ${escape(s.hp)}</small></div>`).join('')}
 <details><summary>结果目录</summary><pre>${escape(t.folder)}</pre></details>
 <p>自动化结果仅覆盖本次运行，画面请在视觉验收中单独检查。</p>
 <div class="buttons"><button class="btn" data-open="runtest">重测</button><button class="primary" data-tab="review">视觉验收</button></div>`);
}
let selected=0;
function shiftShot(i,step){
 const n=app.scenes.length;
 for(let k=1;k<n;k++){
   const j=(i+k*step+n)%n;
   if(app.scenes[j].url)return j;
 }
 return i;
}
function lightbox(i){
 selected=i;
 const s=app.scenes[i];
 if(!s.url)return;
 const ready=app.scenes.filter(x=>x.url),n=ready.length;
 modal(s.name,`<img class="enlarged" src="${s.url}" alt="${s.name}"><div class="buttons">
 <div class="flex">${n>1?`<button class="icon" data-shot="${shiftShot(i,-1)}" aria-label="上一张">${icon('left')}</button>${ready.indexOf(s)+1} / ${n}<button class="icon" data-shot="${shiftShot(i,1)}" aria-label="下一张">${icon('right')}</button>`:''}<small>${s.width} × ${s.height}</small></div>
 <div class="flex"><button class="btn" data-open="image">${icon('save')} 原图</button>
 <button class="primary" data-open="assess">验收此图</button></div></div>`,true);
}
function download(url,file){
 const a=document.createElement('a');a.href=url;a.download=file;document.body.append(a);a.click();a.remove();
}
function exportReview(){
 const md=['# '+app.project+' · 实机视觉验收','',reviewCount()+' / '+app.scenes.length+' 张通过',''];
 for(const s of app.scenes){
   md.push('## '+s.name+' · '+grade(s),'');
   if(!s.url)continue;
   md.push(s.width+' × '+s.height+'　'+(s.date||'随附实机图'),'','图像 SHA-256　'+s.digest,'');
   standards.forEach((v,i)=>md.push('- '+({pass:'通过',fail:'返工'}[s.review?.flags?.[i]]||'待查')+'　'+v));
   md.push('',s.review?.note||'','');
 }
 const url=URL.createObjectURL(new Blob([md.join('\n')],{type:'text/markdown;charset=utf-8'}));
 download(url,'视觉验收-'+app.project+'.md');setTimeout(()=>URL.revokeObjectURL(url),10000);
}
function capture(){
 if(!allowLeave())return;
 modal('实机取帧',`<p>在临时副本中运行 Godot，保存实际视口。取帧结果只归入当前工程。</p>
 <label>场景${sceneSelect().replace('id="scene"','id="capture-scene"')}</label>
 <label>输出尺寸<select id="size"><option value="960x540">960 × 540</option><option value="1280x720" selected>1280 × 720</option><option value="1600x900">1600 × 900</option></select></label>
 <div class="buttons"><button class="btn" data-open="close">取消</button><button class="primary" data-open="shoot">${icon('capture')} 开始取帧</button></div>`);
}
function actions(action){
 switch(action){
 case 'close':dismiss();break;
 case 'info':modal('工程与环境',`<dl><dt>工程</dt><dd>${escape(app.project)}</dd><dt>位置</dt><dd>${escape(app.path)}</dd><dt>主场景</dt><dd>${escape(app.main||'未设置')}</dd><dt>设计尺寸</dt><dd>${app.viewport.map(x=>escape(x||'–')).join(' × ')}</dd><dt>导出预设</dt><dd>${app.presets} 个</dd><dt>工作区</dt><dd>${escape(app.workspace)}</dd><dt>引擎</dt><dd>${app.godot?'Godot '+escape(app.godot)+'<br>'+escape(app.tool):'未检测到 Godot 4'}</dd></dl><p>如需更换引擎或工作区，启动时指定 --godot 或 --workspace。也可以让 Codex 在目标工程打开工坊。</p><div class="buttons"><button class="btn" data-open="switch">切换工程</button></div>`);break;
 case 'help':modal('使用帮助',`<p>「新建工程」将《灯火渡》的可编辑副本放入工作区。已有工程可用 --project 指定，或将项目文件夹放入工作区，再点「刷新列表」。</p>
 <p>运行、测试和取帧会执行工程脚本。请只选择可信工程。试玩使用临时副本，退出后不保留这次的存档。</p>
 <p>样例支持 WASD 和方向键移动，J 灯鸣，空格闪避，E 入门，P 暂停，R 重开。</p>
 <p>画廊可查看实机图，验收时可逐项标记返工，并导出当前记录。技能库提供可以粘贴给 Codex 的任务。</p>
 <div class="buttons"><button class="btn" data-open="info">工程信息</button><button class="primary" data-open="close">知道了</button></div>`);break;
 case 'switch':modal('切换工程',`<p>已收录的工作区　${escape(app.workspace)}</p>
 ${app.projects.map(p=>`<button class="row" data-project="${escape(p.key)}">${icon('folder')} ${escape(p.title)} ${p.key===app.key?icon('check'):''}</button>`).join('')}
 <div class="buttons"><button class="btn" data-open="refresh">刷新列表</button><button class="primary" data-open="new">新建工程</button></div>`);break;
 case 'refresh':if(allowLeave())run('status').then(()=>{if(!dlg.open)actions('switch')});break;
 case 'new':
  modal('新建工程',`<p>从《灯火渡》创建独立的 Godot 4 工程，保留可编辑的角色素材、分支选择和战斗测试。</p>
  <label>工程名称<input type="text" placeholder="例如  月影渡口" maxlength="24" id="name" autocomplete="off"></label>
  <p class="small">保存到 ${escape(app.workspace)} 下的新目录，不会覆盖现有工程。</p>
  <div class="buttons"><button class="btn" data-open="close">取消</button><button class="primary" data-open="create">创建工程</button></div>`);$('name').focus();break;
 case 'create':if(allowLeave())run('create',{name:$('name').value});break;
 case 'play':if(allowLeave())run('play');break;
 case 'test':if(app.test)testResult();else actions('runtest');break;
 case 'runtest':if(allowLeave())run('test');break;
 case 'capture':capture();break;
 case 'shoot':index=Number($('capture-scene').value);run('capture',{case:app.scenes[index].case,size:$('size').value});break;
 case 'review':tab('review');break;
 case 'assess':if(view==='review'&&selected===index){dismiss();break}if(allowLeave()){index=selected;dirty=false;tab('review')}break;
 case 'export':if(!dirty)exportReview();else notify('请先保存当前的验收修改。');break;
 case 'image':download(app.scenes[selected].url,app.project+'-'+app.scenes[selected].name+'.png');break;
 case 'save':
  const flags=standards.map((_,i)=>document.querySelector(`[data-which="${i}"][aria-pressed=true]`)?.dataset.mark||'');
  run('review',{case:app.scenes[index].case,digest:app.scenes[index].digest,flags,note:$('notes').value});break;
 case 'copy':{
   const field=$('copy');field.select();
   navigator.clipboard.writeText(field.value).then(()=>{dismiss();notify('任务已复制，可以粘贴到新的 Codex 会话。')}).catch(()=>{field.select()});break;
 }
 }
}
document.addEventListener('click',e=>{
 const button=e.target.closest('button');
 if(!button||pending||!app)return;
 const d=button.dataset;
 if(d.tab)tab(d.tab);
 else if(d.open)actions(d.open);
 else if(d.project&&allowLeave())run('status',{key:d.project});
 else if(d.shot!==undefined)lightbox(+d.shot);
 else if(d.capture!==undefined){index=+d.capture;capture()}
 else if(d.skill!==undefined){
   const [id,,,title,,example]=skills[d.skill];
   modal(title,`<p>按需调整任务，再复制到 Codex 会话。</p><textarea rows="6" id="copy">使用 $ember-forge:godot-${id} ${escape(example)}</textarea><div class="buttons"><button class="primary" data-open="copy">${icon('copy')} 复制任务</button></div>`);
 }else if(d.mark){
   const pressed=button.getAttribute('aria-pressed')==='true';
   for(const item of button.parentElement.children)item.setAttribute('aria-pressed',item===button&&!pressed);
   dirty=true;
 }
});
document.addEventListener('change',e=>{
 if(e.target.id==='scene'){
  if(allowLeave()){index=Number(e.target.value);render()}else e.target.value=index;
 }
});
document.addEventListener('input',e=>{if(e.target.id==='notes')dirty=true});
document.addEventListener('keydown',e=>{
 if(e.key==='Enter'&&e.target.id==='name'&&!e.isComposing)actions('create');
 if(!dlg.open||!dlg.classList.contains('lightbox'))return;
 if(['ArrowRight','ArrowLeft'].includes(e.key)){
   lightbox(shiftShot(selected,e.key==='ArrowRight'?1:-1));
 }
});
window.addEventListener('beforeunload',e=>{if(dirty){e.preventDefault();e.returnValue=''}});
run('status');
