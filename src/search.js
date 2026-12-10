// Inverted document frequencies weight rare terms more heavily than common words.
const stop = new Set(("a an the to in on of at and or is are was be it my i we you us me can could would should may do does did get how what which when where who does will if for with this that take takes long much about need your have has there any tell please send after before").split(" "));
const groups = [
  "open opened unsealed", "return returns returning", "refund refunds refunded money reimbursement",
  "shipping ship shipment delivery delivered", "item items product products purchase purchases",
  "cost costs price priced fee fees charge charges", "postage label mailing", "pay pays paid",
  "change changes changed changing correct corrected update", "address destination",
  "damaged damage broken", "repair repairs fixing fix", "defect defects defective faulty",
  "warranty guarantee", "cover covers covered coverage", "orders order", "day days",
  "receive received issued", "request requests", "standard regular", "express expedited",
  "last lasts duration period timing", "proof evidence photo photos", "require required include included",
  "parcel parcels package", "accident accidental", "cancel cancellation", "business working"
];
const aliases = new Map();
for (const group of groups) {
  const words = group.split(" ");
  for (const word of words) aliases.set(word, words[0]);
}
function terms(text) {
  return [...new Set((text.toLowerCase().match(/[a-z0-9]+/g) || [])
    .filter(w => !stop.has(w)).map(w => aliases.get(w) || w))];
}
function buildIndex(docs) {
  const rows = [];
  docs.forEach((doc, docId) => doc.pages.forEach(page => {
    // Keep short adjacent sentences together so an exception travels with its rule.
    const chunks = [];
    let chunk = "";
    for (const passage of page.passages) {
      if (chunk && chunk.length + passage.length > 650) {
        chunks.push(chunk); chunk = "";
      }
      chunk += (chunk ? " " : "") + passage;
    }
    if (chunk) chunks.push(chunk);
    for (const passage of chunks) rows.push({docId, page:page.page, passage,
      words:new Set(terms(page.heading + " " + passage))});
  }));
  const counts = new Map();
  for (const row of rows) for (const w of row.words) counts.set(w,(counts.get(w)||0)+1);
  return {rows, counts};
}
function search(index, question) {
  const query = terms(question);
  if (!query.length) return null;
  const weight = w => 1 + Math.log((index.rows.length+1)/((index.counts.get(w)||0)+1));
  const total = query.reduce((a,w)=>a+weight(w),0);
  const ranked = index.rows.map(row=>{
    const matched = query.filter(w=>row.words.has(w));
    const coverage = matched.reduce((a,w)=>a+weight(w),0)/total;
    return {row,coverage,matched:matched.length};
  }).sort((a,b)=>b.coverage-a.coverage);
  const top = ranked[0];
  if (!top || top.coverage < 0.68 || !top.matched) return null;
  if (ranked[1] && top.coverage - ranked[1].coverage < 0.06) return null;
  return {docId:top.row.docId,page:top.row.page,passage:top.row.passage};
}
if (typeof module !== "undefined" && module.exports) module.exports={buildIndex,search};
