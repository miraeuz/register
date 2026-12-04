import {test} from 'node:test';
import assert from 'node:assert/strict';
import {pageForPath,readDraft,validRegistryRecord} from '../src/portal-utils.js';
const now=1_800_000_000_000;
const defaults={firstName:'',essay:'',interests:[],parentConsent:false,rulesConsent:false,privacyConsent:false};
test('GitHub project base path and explicit index links',()=>{
 for(const [path,expected] of [['/school/','home'],['/school/index.html','home'],['/school/register/','register'],['/school/register','register'],['/school/register/index.html','register'],['/school/verify/index.html','verify'],['/school/verify/','verify'],['/school/not-found','home']])assert.equal(pageForPath(path,'/school/'),expected);
});
test('root-domain routes',()=>{assert.equal(pageForPath('/register/index.html','/'),'register');assert.equal(pageForPath('/verify/','/'),'verify');});
test('restores draft but never stored consent or unknown fields',()=>{
 const r=readDraft(JSON.stringify({time:now-100,step:2,id:'a'.repeat(32),data:{firstName:'Ali',essay:123,interests:['Python',null,{}],parentConsent:true,rulesConsent:true,privacyConsent:true,other:'x'}}),defaults,now);
 assert.equal(r.step,2);assert.equal(r.data.firstName,'Ali');assert.equal(r.data.essay,'');assert.deepEqual(r.data.interests,['Python']);assert.equal(r.data.parentConsent,false);assert.equal(r.data.rulesConsent,false);assert.equal(r.data.privacyConsent,false);assert.equal(r.data.other,undefined);assert.equal(r.id,'a'.repeat(32));
});
test('expired or future-dated draft is discarded',()=>{for(const time of [now+1,now-7200000,undefined])assert.equal(readDraft(JSON.stringify({time,data:{}}),defaults,now),null);});
test('invalid draft metadata is normalized',()=>{const r=readDraft(JSON.stringify({time:now,step:1.5,id:'not-a-code',data:{interests:'bad'}}),defaults,now);assert.equal(r.step,0);assert.equal(r.id,undefined);assert.deepEqual(r.data.interests,[]);});
test('registry validates complete record before display',()=>{
 const r={status:'confirmed',receipt:'SH-0123456789AB',submitted:'2026-12-04T18:00:00+05:00',pdf_hash:'a'.repeat(64)};
 assert.equal(validRegistryRecord(r),true);for(const bad of [null,{}, {...r,submitted:'bad'}, {...r,pdf_hash:'bad'}, {...r,status:'unknown'}, {...r,receipt:'bad'}])assert.equal(validRegistryRecord(bad),false);
});
