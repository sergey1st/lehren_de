/* Browser-only learning domain and persistence. No network writes. */
const ER = (()=>{
 const key='er-v01-progress'; const clone=o=>JSON.parse(JSON.stringify(o));
 const now=()=>new Date().toISOString(); const uid=()=>globalThis.crypto?.randomUUID?.()||`${Date.now()}-${Math.random().toString(36).slice(2)}`;
 function fresh(){return {storageVersion:1,route:'R1',cursor:null,exercises:{},attempts:[],lexical:{},reviews:{},step:0,createdAt:now(),updatedAt:now()}}
 function datePlus(days,date=new Date()){const d=new Date(date);d.setDate(d.getDate()+days);return d.toISOString()}
 function initialStatus(result,recognition,hints){if(result==='target'||result==='hard')return hints?2:3;if(recognition==='yes')return 1;if(recognition==='no')return 0;return null}
 function schedule(state,attempt){
  if(state.courseCompletedAt||!attempt.reviewable||!attempt.targetId||attempt.phase==='retry'||attempt.result==='skipped')return;
  const id=attempt.targetId, old=state.lexical[id]||{status:null,highestStatus:null,totalAttempts:0,independentAttempts:0,assistedAttempts:0,failedAttempts:0,reviewCount:0};
  const success=['target','hard'].includes(attempt.result), independent=success&&!attempt.hintCount&&!attempt.modelSeenBeforeAttempt;
  const prevExposure=old.lastModelExposureAt; const currentSeries=state.attempts.find(a=>a.seriesId===attempt.seriesId&&['initial','review'].includes(a.phase));
  let status=initialStatus(attempt.result,attempt.recognition,attempt.hintCount),days=1,reason='FAILED';
  if(success){if(attempt.hintCount||attempt.modelSeenBeforeAttempt){status=2;reason='ASSISTED'}else{days=attempt.result==='hard'?2:4;reason=attempt.result==='hard'?'HARD':'GOOD';status=3}}
  if(attempt.phase==='transfer'){
   if(independent){status=4;old.lastSuccessfulTransferAt=attempt.submittedAt;days=7;reason='TRANSFER'}else {status=old.status;days=1;reason='FAILED'}
   if(currentSeries&&(!['target','hard'].includes(currentSeries.result)||currentSeries.hintCount||currentSeries.modelSeenBeforeAttempt)){days=1;reason='MODEL'}
  }
  if(attempt.phase==='review'&&independent&&old.lastSuccessfulTransferAt&&prevExposure&&Date.parse(attempt.submittedAt)-Date.parse(prevExposure)>=7*864e5){status=5;days=14;reason='CONSOLIDATED'}
  if(attempt.phase==='review')old.reviewCount=(old.reviewCount||0)+1;
  if(attempt.modelRevealed)old.lastModelExposureAt=attempt.submittedAt;
  old.status=status;old.highestStatus=status===null?old.highestStatus:Math.max(old.highestStatus??0,status);old.totalAttempts++;
  if(independent){old.independentAttempts++;old.lastIndependentAt=attempt.submittedAt}else if(success)old.assistedAttempts++;else if(attempt.result==='failed')old.failedAttempts++;
  old.lastAttemptAt=attempt.submittedAt;old.nextReviewAt=datePlus(days,new Date(attempt.submittedAt));state.lexical[id]=old;
  state.reviews[id]={targetId:id,dueAt:old.nextReviewAt,reason,immediateAt:reason==='FAILED'?state.step+3:reason==='MODEL'?(state.reviews[id]?.immediateAt??state.step+3):null, cueIndex:(old.reviewCount||0)%3};
 }
 function addAttempt(state,a){if(state.attempts.some(x=>x.id===a.id))return;state.attempts.push(a);schedule(state,a)}
 function due(state){if(state.courseCompletedAt)return [];return Object.values(state.reviews).filter(r=>Date.parse(r.dueAt)<=Date.now()||(r.immediateAt!==null&&r.immediateAt<=state.step)).sort((a,b)=>(a.reason==='FAILED'?-1:0)-(b.reason==='FAILED'?-1:0)||a.dueAt.localeCompare(b.dueAt)).slice(0,10)}
 let db=null, mode='memory';
 function request(r){return new Promise((ok,no)=>{r.onsuccess=()=>ok(r.result);r.onerror=()=>no(r.error)})}
 function txDone(t){return new Promise((ok,no)=>{t.oncomplete=ok;t.onerror=()=>no(t.error);t.onabort=()=>no(t.error||Error('transaction aborted'))})}
 async function open(){try{const r=indexedDB.open('english-reactivation-v01',1);r.onupgradeneeded=()=>{r.result.createObjectStore('progress');r.result.createObjectStore('recordings',{keyPath:'id'})};db=await request(r);mode='idb';return await request(db.transaction('progress').objectStore('progress').get('current'))||fresh()}catch(e){try{const s=localStorage.getItem(key);mode='local';return s?JSON.parse(s):fresh()}catch{mode='memory';return fresh()}}}
 async function save(s){s.updatedAt=now();if(mode==='idb'){const t=db.transaction('progress','readwrite');t.objectStore('progress').put(clone(s),'current');await txDone(t)}else if(mode==='local'){localStorage.setItem(key,JSON.stringify(s))}}
 async function recordings(){return db?await request(db.transaction('recordings').objectStore('recordings').getAll()):[]}
 async function putRecording(r){if(!db)throw Error('IndexedDB недоступна');const t=db.transaction('recordings','readwrite');t.objectStore('recordings').put(r);await txDone(t)}
 async function deleteRecording(id){if(!db)return;const t=db.transaction('recordings','readwrite');t.objectStore('recordings').delete(id);await txDone(t)}
 async function clearRecordings(){if(!db)return;const t=db.transaction('recordings','readwrite');t.objectStore('recordings').clear();await txDone(t)}
 return {fresh,clone,uid,now,datePlus,addAttempt,due,open,save,recordings,putRecording,deleteRecording,clearRecordings,mode:()=>mode};
})();
