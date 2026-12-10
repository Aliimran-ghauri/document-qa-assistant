const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {buildIndex,search} = require('../src/search.js');
const html = fs.readFileSync(path.join(__dirname,'../index.html'),'utf8');
const docs = JSON.parse(html.match(/const documents = (\[[^\n]+\]);/)[1]);
const index = buildIndex(docs);
const cases = [
 ['Can I return an opened item?', 'returns-and-refunds.pdf',1],
 ['When will I get my refund?', 'returns-and-refunds.pdf',2],
 ['Who pays return postage?', 'returns-and-refunds.pdf',3],
 ['How long does standard delivery take?', 'shipping-and-delivery.pdf',1],
 ['How much does express shipping cost?', 'shipping-and-delivery.pdf',2],
 ['Can I change my delivery address?', 'shipping-and-delivery.pdf',3],
 ['What does the warranty cover?', 'warranty-and-repairs.pdf',1],
 ['How do I request a repair?', 'warranty-and-repairs.pdf',2],
 ['Do you offer gift wrapping?',null],
 ['Can I pay with cryptocurrency?',null],
 ['Is Saturday delivery available?',null],
 ['Is the warranty transferable?',null]
];
for(const [q,file,page] of cases){
 const found=search(index,q);
 if(file===null)assert.equal(found,null,q);
 else {
  assert.ok(found,q);assert.equal(docs[found.docId].name,file,q);assert.equal(found.page,page,q);
  const source=docs[found.docId].pages.find(p=>p.page===page).passages.join(' ');
  assert.ok(source.includes(found.passage),q);
 }
 console.log('PASS',q);
}
console.log(cases.length+' sample checks passed.');
