import {test} from 'node:test';import assert from 'node:assert/strict';import {readFileSync} from 'node:fs';import {validate} from '../src/validation.js';
const sample=JSON.parse(readFileSync(new URL('./sample.json',import.meta.url),'utf8'));
test('valid form and phone normalization',()=>{const r=validate(sample);assert.deepEqual(r.errors,{});assert.equal(r.data.parentPhone,'+998900000000')});
for(const [k,v] of [['parentPhone',''],['parentConsent',false],['grade','7-A'],['birthDate','2012-02-31'],['essay','short'],['studentPhone',sample.parentPhone],['firstName','123'],['skills','emoji 🐍']])test('reject invalid '+k,()=>assert.ok(validate({...sample,[k]:v}).errors[k]));
test('normalize Uzbek and Cyrillic',()=>assert.deepEqual(validate({...sample,firstName:'Gʻayrat',skills:'Python va Ўзбек тили'}).errors,{}));
