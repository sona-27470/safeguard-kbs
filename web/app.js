'use strict';
const $ = (selector) => document.querySelector(selector);
const content = $('#content');
const status = $('#status');
const state = {knowledge: null, answers: {}, step: 0, result: null, view: 'home', busy: false, revision: 0};
const own = (obj, key) => Object.hasOwn(obj, key);
const esc = (value) => String(value).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const titleCase = (fact) => fact.replaceAll('_', ' ');
const points = (n) => Number(n).toFixed(2);
const questions = () => state.knowledge.questions;
const rules = () => state.knowledge.rules;
const qById = (id) => questions().find(q => q.id === id);
const rById = (id) => rules().find(r => r.id === id);
const factLabel = (fact) => questions().flatMap(q => q.options).find(o => o.fact === fact)?.label || titleCase(fact);
const message = (text = '') => {status.textContent = text;};
const metric = (number, title) => `<div class="metric"><strong>${esc(number)}</strong><span>${esc(title)}</span></div>`;
const button = (text, action, style='secondary', extra='') => `<button type="button" class="${style}" data-action="${action}" ${extra}>${esc(text)}</button>`;
function go(view, focus = true) {
  state.view = view;
  document.querySelectorAll('nav button').forEach(b => b.dataset.view === view ? b.setAttribute('aria-current','page') : b.removeAttribute('aria-current'));
  render();
  if (focus) { $('#main').focus({preventScroll:true}); window.scrollTo(0,0); }
}
function setAnswer(id, value) {
  state.answers[id] = value; state.result = null; state.revision++;
}
function restart() {state.answers = {}; state.step = 0; state.result = null; state.revision++; message('Session cleared.'); go('home');}
function render() {
  if (!state.knowledge) return;
  const views = {home: home, builder: builder, results: results, rules: ruleExplorer};
  content.innerHTML = views[state.view]();
  if (state.view === 'rules') updateRules();
  if (state.view === 'results' && state.result) updateProofs();
}
function home() {
  return `<div class="hero"><span class="eyebrow">Explainable symbolic AI</span><h1>Explore decisions.<br>Understand the reasoning.</h1><p>Build an invented domestic-violence scenario, map answers to facts, and inspect how the original coursework IF–THEN rules produce an illustrative result.</p><div class="actions">${button('Build a scenario','start','primary')}${button('Explore the rules','rules')}</div></div>
  <div class="metrics">${metric(questions().length,'Question blocks')}${metric(rules().length,'Coursework rules')}${metric('3','Aggregation meta-rules')}</div>
  <div class="section-head"><h2>Sample scenarios</h2><span class="muted">Pre-filled synthetic examples</span></div><div class="samples">${state.knowledge.scenarios.map(s=>`<article class="sample"><h3>${esc(s.title)}</h3><p>${esc(s.description)}</p>${button('Load example','sample','secondary',`data-id="${esc(s.id)}"`)}</article>`).join('')}</div>
  <div class="section-head"><h2>How it works</h2></div><div class="two-cols"><div class="panel"><h3>Facts → proof</h3><p>Each rule is checked against known, false and unknown facts. The evidence behind every match stays visible.</p></div><div class="panel"><h3>Proof → illustration</h3><p>Weighted coursework parameters and three meta-rules demonstrate aggregation; they are not measured probabilities.</p></div></div>`;
}
function option(name, val, text, checked, type='radio') {
  return `<label class="option"><input type="${type}" name="${name}" value="${esc(val)}" ${checked?'checked':''}>${esc(text)}</label>`;
}
function builder() {
  const total = questions().length;
  const answered = questions().filter(q=>own(state.answers,q.id)).length;
  const progress = `<p>${answered} of ${total} blocks reviewed</p><progress class="progress" max="${total}" value="${answered}">${answered}/${total}</progress>`;
  if (state.step >= total) return review(progress);
  const q = questions()[state.step]; const a = state.answers[q.id];
  let input = '';
  if (q.block_type === 'multi') {
    input = `<p>Select the reported items, or explicitly choose none or unknown.</p>${q.options.map(o=>option('multi',o.fact,o.label,Array.isArray(a)&&a.includes(o.fact),'checkbox')).join('')}${option('multi','__none__','None reported',Array.isArray(a)&&a.length===0,'checkbox')}${option('multi','__unknown__','Unknown / not specified',a===null,'checkbox')}`;
  } else if (q.block_type === 'binary') {
    input = option('answer','yes','Yes',a===true)+option('answer','no','No',a===false)+option('answer','unknown','Unknown / not specified',a===null);
  } else {
    input = `<p>0 = none / not at all · 10 = extreme / maximum</p><div class="scale-options">${Array.from({length:11},(_,i)=>`<label><input type="radio" name="answer" value="${i}" ${a===i?'checked':''}>${i}</label>`).join('')}</div>${option('answer','unknown','Unknown / not specified',a===null)}`;
  }
  return `<div class="workspace-head"><span class="eyebrow">Scenario builder</span><h1>Invented scenario</h1>${progress}</div><div class="builder-layout"><aside class="panel steps" aria-label="Question navigation">${questions().map((item,i)=>`<button class="step ${i===state.step?'active':''}" data-action="step" data-index="${i}" ${i===state.step?'aria-current="step"':''}><span>${own(state.answers,item.id)?'✓':i+1}</span>${esc(item.id)}<small>${esc(item.section)}</small></button>`).join('')}${button('Review all','review')}</aside><article class="panel question"><span class="eyebrow">${esc(q.section)} · ${state.step+1}/${total}</span><h2>${esc(q.prompt)}</h2><details class="why"><summary>Why this question is included</summary><p>${esc(q.why)}</p></details><fieldset><legend class="sr-only">Answer for ${esc(q.id)}</legend>${input}</fieldset><div id="question-error" role="alert"></div><div class="nav-bottom">${button('Back','back','secondary',state.step===0?'disabled':'')}${button(state.step===total-1?'Review scenario':'Continue','next','primary')}</div><div class="actions">${button('Review all blocks','review','ghost')}</div></article></div>`;
}
function answerText(q) {
  if (!own(state.answers,q.id)) return 'Not reviewed'; const a=state.answers[q.id];
  if (a===null) return 'Unknown'; if (Array.isArray(a)) return a.length?a.map(factLabel).join('; '):'None reported';
  if (typeof a==='boolean') return a?'Yes':'No'; return `${a} / 10`;
}
function review(progress) {
  return `<div class="workspace-head"><span class="eyebrow">Scenario builder</span><h1>Review your scenario</h1>${progress}</div><div class="panel"><p>Unreviewed or unknown blocks remain unknown to the inference engine. You can still explore partial evidence.</p>${questions().map((q,i)=>`<div class="review-row"><div><strong>${esc(q.id)} · ${esc(q.section)}</strong><p>${esc(answerText(q))}</p></div>${button('Edit','step','secondary',`data-index="${i}"`)}</div>`).join('')}<div class="actions">${button('Run inference','infer','primary',state.busy?'disabled':'')}${button('Back to questions','back')}</div></div>`;
}
function ruleMarkup(rule, proof) {
  const mark = proof ? `<span class="badge ${esc(proof.status)}">${esc(proof.status)}</span>` : `<span class="badge">Priority ${rule.priority}</span>`;
  const display=rule.label.replace(/^[A-Z-]+\s+—\s+/,'');
  const cond = rule.conditions.map(f=>{const v=proof?.conditions[f];return `<li><span>${esc(factLabel(f))}</span><strong>${proof?(v===null?'Unknown':v?'True':'False'):'Required'}</strong></li>`;}).join('');
  return `<details class="rule"><summary>${mark}${esc(rule.id)} <span>· ${esc(display)}</span></summary><ul class="conditions">${cond}</ul><p class="cover">Illustrative weight ${points(rule.weight)} × coefficient ${points(rule.confidence)}${proof?` · contribution ${points(proof.contribution)}`:''}</p></details>`;
}
function results() {
  if (!state.result) return `<div class="workspace-head"><h1>Inference results</h1><p>Run a fictional scenario to inspect its proof trace.</p>${button('Open scenario builder','builder','primary')}</div>`;
  const r = state.result, matches=r.proofs.filter(p=>p.status==='matched').length, unknown=r.proofs.filter(p=>p.status==='unresolved').length;
  return `<div class="workspace-head"><span class="eyebrow">Inference results</span><h1>Evidence &amp; reasoning</h1><p>Results reflect only the facts supplied to this coursework rule engine.</p></div><div class="result-summary"><span class="eyebrow">Illustrative band · not a safety determination</span><h2>${esc(r.verdict_label)}${r.unknown_blocks.length?' · partial evidence':''}</h2><p>${esc(r.verdict_detail)} A below-threshold result does not mean a situation is safe.</p></div>${r.unknown_blocks.length?`<div class="alert">Unknown or unreviewed blocks: ${esc(r.unknown_blocks.join(', '))}. Unresolved rules cannot be counted as matched.</div>`:''}${r.conflicts.map(c=>`<div class="alert">${esc(c)}</div>`).join('')}
  <div class="result-grid">${metric(points(r.raw_score),'Raw illustrative points')}${metric(points(r.protective_total),'Support-factor subtraction')}${metric(points(r.adjusted_score),'Adjusted illustrative points')}${metric(matches,'Matched rules')}${metric(unknown,'Unresolved rules')}${metric(r.proofs.length-matches-unknown,'Blocked rules')}</div>
  <div class="two-cols"><article class="panel"><h2>Meta-rule decisions</h2>${r.meta_rules_applied.length?`<ul class="plain-list">${r.meta_rules_applied.map(m=>`<li>${esc(m)}</li>`).join('')}</ul>`:'<p>No override or multiplier was applied.</p>'}</article><article class="panel"><h2>Positive facts outside matched rules</h2><p>These facts are retained for transparency, even without a scoring match. They do not add points.</p>${r.observations.length?`<ul class="plain-list">${r.observations.map(f=>`<li>${esc(factLabel(f))}</li>`).join('')}</ul>`:'<p>No additional positive facts.</p>'}</article></div>
  <div class="section-head"><h2>Rule proof trace</h2><span class="muted">${r.proofs.length} goals evaluated</span></div><div class="filters"><label>Show proof status<select id="proof-filter"><option value="all">All rules</option><option value="matched">Matched</option><option value="unresolved">Unresolved</option><option value="blocked">Blocked</option></select></label></div><div id="proof-list" class="rule-list"></div><div class="actions">${button('Edit scenario','review','primary')}${button('New scenario','start')}</div>`;
}
function updateProofs(){const f=$('#proof-filter').value;const p=state.result.proofs.filter(x=>f==='all'||x.status===f);$('#proof-list').innerHTML=p.map(x=>ruleMarkup(rById(x.id),x)).join('')||'<div class="empty">No rules with this status.</div>';}
function ruleExplorer(){return `<div class="workspace-head"><span class="eyebrow">Knowledge base</span><h1>Explore the IF–THEN rules</h1><p>Search ${rules().length} explicit conjunctions. Coefficients and weights are demonstration constants, not clinical measurements.</p></div><div class="filters"><label>Search rules<input id="rule-search" type="search" placeholder="Rule ID, condition or label"></label><label>Priority<select id="priority-filter"><option value="all">All priorities</option>${[1,2,3,4,5].map(n=>`<option value="${n}">${n}</option>`).join('')}</select></label></div><p id="rule-count" aria-live="polite"></p><div id="rule-list" class="rule-list"></div>`;}
function updateRules(){const query=$('#rule-search').value.toLowerCase().trim(),p=$('#priority-filter').value;const list=rules().filter(r=>(p==='all'||String(r.priority)===p)&&[r.id,r.label,...r.conditions,...r.conditions.map(factLabel)].join(' ').toLowerCase().includes(query));$('#rule-count').textContent=`${list.length} of ${rules().length} rules`;$('#rule-list').innerHTML=list.map(r=>ruleMarkup(r)).join('')||'<div class="empty">No matching rules.</div>';}
function capture(){
  if(state.view!=='builder'||state.step>=questions().length)return true;
  const q=questions()[state.step]; const checked=[...content.querySelectorAll('input:checked')].map(x=>x.value);
  if(!checked.length){if(own(state.answers,q.id)){delete state.answers[q.id];state.result=null;state.revision++;}return false;}
  let answer;
  if(q.block_type==='multi') answer=checked.includes('__unknown__')?null:checked.includes('__none__')?[]:checked;
  else answer=checked[0]==='unknown'?null:q.block_type==='binary'?checked[0]==='yes':Number(checked[0]);
  if(JSON.stringify(state.answers[q.id])!==JSON.stringify(answer))setAnswer(q.id,answer);
  return true;
}
async function infer(){
  if(state.busy)return;state.busy=true;const revision=state.revision;render();message('Evaluating rules…');
  try{const response=await fetch('/api/assess',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({answers:state.answers})});const result=await response.json();if(!response.ok)throw new Error(result.error);if(revision===state.revision){state.result=result;message('Inference complete.');go('results');}}
  catch(e){message(`Unable to run inference: ${e.message}`);}
  finally{state.busy=false;if(state.view==='builder')render();}
}
document.addEventListener('click',e=>{
  const b=e.target.closest('button'); if(!b||!state.knowledge)return;
  if(b.id==='clear'){restart();return;}
  if(b.dataset.view){capture();go(b.dataset.view);return;}
  const a=b.dataset.action;if(!a)return;
  if(a==='start'){state.answers={};state.result=null;state.revision++;state.step=0;message();go('builder');}
  else if(a==='sample'){const s=state.knowledge.scenarios.find(x=>x.id===b.dataset.id);state.answers=structuredClone(s.answers);state.result=null;state.revision++;state.step=questions().length;message(`Loaded ${s.title}.`);go('builder');}
  else if(a==='rules'||a==='builder')go(a);
  else if(a==='review'){capture();state.step=questions().length;go('builder');}
  else if(a==='step'){capture();state.step=Number(b.dataset.index);go('builder');}
  else if(a==='back'){capture();state.step=Math.max(0,state.step-1);go('builder');}
  else if(a==='next'){if(!capture()){$('#question-error').textContent='Choose an answer or mark this block unknown.';return;}state.step++;go('builder');}
  else if(a==='infer')infer();
});
content.addEventListener('change',e=>{
  const input=e.target;
  if(input.name==='multi'&&input.checked){const exclusive=input.value.startsWith('__');content.querySelectorAll('input[name=multi]').forEach(x=>{if(x!==input&&(exclusive||x.value.startsWith('__')))x.checked=false;});}
  if(input.name==='multi'||input.name==='answer') {capture();const error=$('#question-error');if(error)error.textContent='';}
  if(input.id==='priority-filter')updateRules();if(input.id==='proof-filter')updateProofs();
});
content.addEventListener('input',e=>{if(e.target.id==='rule-search')updateRules();});
fetch('/api/knowledge').then(r=>{if(!r.ok)throw new Error('Knowledge base unavailable');return r.json();}).then(k=>{state.knowledge=k;go('home',false);}).catch(()=>{content.innerHTML='<h1>Workspace unavailable</h1><p>Restart the local server and reload this page.</p>';});
