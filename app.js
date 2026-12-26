"use strict";
const form=document.getElementById("checklist");
const controls=Array.from(form.querySelectorAll("select[data-check]"));
function counts(values){const c=[0,0,0];for(const v of values){const n=/^[012]$/.test(v)?Number(v):0;c[n]++;}return c;}
function update(){counts(controls.map(x=>x.value)).forEach((n,i)=>{document.getElementById("count-"+i).textContent=String(n);});}
form.addEventListener("change",update);
form.addEventListener("reset",event=>{event.preventDefault();for(const control of controls)control.value="0";update();});
update();
