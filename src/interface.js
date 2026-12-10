const index = buildIndex(documents);
const urls = documents.map(doc=>{
  const bytes=Uint8Array.from(atob(doc.data), c=>c.charCodeAt(0));
  return URL.createObjectURL(new Blob([bytes],{type:"application/pdf"}));
});
const el = id => document.getElementById(id);
documents.forEach((doc,i)=>{
  const li=document.createElement("li"), link=document.createElement("a"), detail=document.createElement("small");
  link.href=urls[i];link.target="_blank";link.rel="noopener";link.textContent=doc.title;
  detail.textContent=doc.pages.length+" indexed pages";li.append(link,detail);el("library").append(li);
});
function answer(question) {
  el("q").value=question;
  const found=search(index,question);
  el("result").hidden=false;
  el("result-title").textContent=found?"Answer from the handbook":"No supported answer";
  el("reference").hidden=!found;
  el("passage").textContent=found?found.passage:"I couldn’t identify a passage that answers this question. Try a more specific question or check the source documents.";
  if (found) {
    const doc=documents[found.docId];
    el("citation").href=urls[found.docId]+"#page="+found.page;
    el("citation").textContent=doc.name+" · page "+found.page+" ↗";
  } else {
    el("citation").removeAttribute("href");el("citation").textContent="";
  }
}
document.querySelector("form").addEventListener("submit",event=>{
  event.preventDefault();if(el("q").value.trim())answer(el("q").value.trim());
});
document.querySelectorAll("[data-q]").forEach(b=>b.addEventListener("click",()=>answer(b.dataset.q)));
