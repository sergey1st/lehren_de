const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const ctx=vm.createContext({console,Date,Math,JSON});vm.runInContext(fs.readFileSync('src/engine.js','utf8')+'\nglobalThis.testER=ER;',ctx);const E=ctx.testER,s=E.fresh();
const base={targetId:'LEX-X',reviewable:true,seriesId:'s1',submittedAt:E.now(),hintCount:0,modelRevealed:true,modelSeenBeforeAttempt:false};
E.addAttempt(s,{...base,id:'a',phase:'initial',result:'failed',recognition:'yes'});assert.equal(s.lexical['LEX-X'].status,1);assert.equal(s.reviews['LEX-X'].reason,'FAILED');assert.equal(s.reviews['LEX-X'].immediateAt,3);
E.addAttempt(s,{...base,id:'a',phase:'initial',result:'failed',recognition:'yes'});assert.equal(s.attempts.length,1);
E.addAttempt(s,{...base,id:'b',phase:'retry',result:'target',modelSeenBeforeAttempt:true});assert.equal(s.lexical['LEX-X'].status,1);
E.addAttempt(s,{...base,id:'c',phase:'transfer',result:'target',modelRevealed:false});assert.equal(s.lexical['LEX-X'].status,4);assert.equal(s.reviews['LEX-X'].reason,'MODEL');assert.equal(s.reviews['LEX-X'].immediateAt,3);
s.step=3;assert.equal(E.due(s).length,1);
E.addAttempt(s,{...base,id:'d',seriesId:'s2',phase:'review',result:'target',hintCount:1});assert.equal(s.lexical['LEX-X'].status,2);assert.equal(s.reviews['LEX-X'].reason,'ASSISTED');
E.addAttempt(s,{...base,id:'e',targetId:'LEX-Y',phase:'initial',result:'alternative',recognition:'yes'});assert.equal(s.lexical['LEX-Y'].status,1);
E.addAttempt(s,{...base,id:'f',targetId:'LEX-Z',reviewable:false,phase:'initial',result:'target'});assert.equal(s.lexical['LEX-Z'],undefined);
console.log('PASS: scheduler, evidence separation, deduplication, immediate queue, hint support, alternative answer, non-reviewable stimulus.');

s.courseCompletedAt=E.now();const previous=JSON.stringify(s.reviews);E.addAttempt(s,{...base,id:'terminal',targetId:'LEX-LAST',phase:'initial',result:'target'});assert.equal(JSON.stringify(s.reviews),previous);assert.equal(E.due(s).length,0);console.log('PASS: end-of-course stops review creation and delivery.');
