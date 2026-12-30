"use strict";
const links=[...document.querySelectorAll("[data-case]")],panels=[...document.querySelectorAll("[data-panel]")];
function select(id){
  if(!links.some(l=>l.dataset.case===id))id="stale";
  for(const a of links){if(a.dataset.case===id)a.setAttribute("aria-current","true");else a.removeAttribute("aria-current");}
  for(const p of panels)p.hidden=p.dataset.panel!==id;
}
function fromHash(){select(location.hash.startsWith("#case-")?location.hash.slice(6):"stale");}
for(const a of links)a.addEventListener("click",e=>{
  e.preventDefault();history.replaceState(null,"","#case-"+a.dataset.case);select(a.dataset.case);
});
window.addEventListener("hashchange",fromHash);fromHash();
