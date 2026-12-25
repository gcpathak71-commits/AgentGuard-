"use strict";
const $ = (id) => document.getElementById(id);
const glyphs={A:["01110","10001","10001","11111","10001","10001","10001"],G:["01111","10000","10000","10111","10001","10001","01110"],E:["11111","10000","10000","11110","10000","10000","11111"],N:["10001","11001","11001","10101","10011","10011","10001"],T:["11111","00100","00100","00100","00100","00100","00100"],S:["01111","10000","10000","01110","00001","00001","11110"],C:["01111","10000","10000","10000","10000","10000","01111"],O:["01110","10001","10001","10001","10001","10001","01110"],R:["11110","10001","10001","11110","10100","10010","10001"],L:["10000","10000","10000","10000","10000","10000","11111"]};
glyphs.D=["11110","10001","10001","10001","10001","10001","11110"];glyphs.U=["10001","10001","10001","10001","10001","10001","01110"];
const ns="http://www.w3.org/2000/svg", svg=document.createElementNS(ns,"svg");svg.setAttribute("viewBox","0 0 59 7");["AGENTGUARD"].forEach((line,y)=>[...line].forEach((c,x)=>(glyphs[c]||[]).forEach((row,j)=>[...row].forEach((v,i)=>{if(v==="1"){const r=document.createElementNS(ns,"rect");r.setAttribute("x",x*6+i);r.setAttribute("y",y*11+j);r.setAttribute("width","1");r.setAttribute("height","1");svg.append(r);}}))));$("pixel-title").append(svg);
let token,selected="passing",upload=null,currentReport=null,running=false,runNumber=0;
function message(text){$("message").textContent=text;}
function selectExample(button){if(running)return;selected=button.dataset.example;upload=null;$("fixture").value="";$("file-label").textContent="JSON / YAML · MAX 256 KiB";document.querySelectorAll(".choice").forEach(b=>{b.classList.toggle("selected",b===button);b.setAttribute("aria-pressed",String(b===button));});message("Scenario selected. Ready to evaluate.");}
document.querySelectorAll(".choice").forEach(b=>b.addEventListener("click",()=>selectExample(b)));
$("fixture").addEventListener("change",async()=>{const file=$("fixture").files[0];if(!file)return;if(file.size>262144||! /\.(json|ya?ml)$/i.test(file.name)){message("Choose a JSON or YAML file no larger than 256 KiB.");$("fixture").value="";return;}upload={content:await file.text(),format:/\.json$/i.test(file.name)?"json":"yaml"};$("file-label").textContent=file.name;document.querySelectorAll(".choice").forEach(b=>{b.classList.remove("selected");b.setAttribute("aria-pressed","false");});message("Fixture loaded locally. Ready to evaluate.");});
function render(report){currentReport=report;const counts=report.counts,status=counts.error?"ERROR":counts.fail?"FAIL":"PASS";$("verdict").className="verdict "+status;$("verdict").textContent=status;$("summary").textContent=report.suite_name;$("elapsed").textContent=report.elapsed_ms.toFixed(2)+" ms";for(const key of ["pass","fail","error","total"])$(key+"-count").textContent=counts[key];const checks=report.cases.flatMap(c=>c.checks.map(check=>({...check,case_id:c.case_id})));$("check-count").textContent=checks.length+" CHECKS";$("checks").replaceChildren();checks.forEach((check,index)=>{const row=document.createElement("div");row.className="check";const number=document.createElement("span");number.className="check-index";number.textContent=String(index+1).padStart(2,"0");const details=document.createElement("div"),name=document.createElement("div"),reason=document.createElement("div");name.className="check-name";name.textContent=check.check_type;reason.className="check-reason";reason.textContent=check.case_id+" / "+check.reason_code;details.append(name,reason);const badge=document.createElement("span");badge.className="badge "+check.status;badge.textContent=check.status;row.append(number,details,badge);$("checks").append(row);});$("download").disabled=false;$("run-id").textContent="RUN / "+String(++runNumber).padStart(3,"0");message(status+" — "+checks.length+" checks evaluated. Redacted report ready.");}
$("run").addEventListener("click",async()=>{if(running||!token)return;running=true;$("run").disabled=true;$("fixture").disabled=true;$("download").disabled=true;currentReport=null;document.body.classList.add("busy");$("verdict").className="verdict";$("verdict").textContent="RUNNING_";$("summary").textContent="Evaluating local fixture…";$("run-id").textContent="IN PROGRESS";message("Running deterministic checks…");try{const response=await fetch("/api/run",{method:"POST",headers:{"Content-Type":"application/json","X-AgentGuard-Token":token},body:JSON.stringify(upload||{example:selected})});const data=await response.json();if(!response.ok)throw new Error(data.error||"Evaluation could not complete.");render(data.report);}catch(error){$("verdict").className="verdict ERROR";$("verdict").textContent="ERROR";$("summary").textContent="No fresh evaluation report was created.";$("checks").replaceChildren();$("check-count").textContent="NO DATA";$("run-id").textContent="RUN REJECTED";$("elapsed").textContent="— ms";for(const key of ["pass","fail","error","total"])$(key+"-count").textContent="—";message(error.message);}finally{running=false;$("run").disabled=false;$("fixture").disabled=false;document.body.classList.remove("busy");}});
$("download").addEventListener("click",()=>{if(!currentReport)return;const url=URL.createObjectURL(new Blob([JSON.stringify(currentReport,null,2)+"\n"],{type:"application/json"}));const link=document.createElement("a");link.href=url;link.download="agentguard-report.json";link.click();setTimeout(()=>URL.revokeObjectURL(url),1000);});
fetch("/api/session").then(r=>{if(!r.ok)throw new Error();return r.json();}).then(data=>{token=data.token;$("connection").textContent="LOCAL / CONNECTED";$("run").disabled=false;message("Local engine connected. Select a suite to begin.");}).catch(()=>{$("connection").textContent="DISCONNECTED";message("Could not connect to the local engine. Restart agentguard serve and reload.");});

// Original low-resolution globe; no image services or external assets.
(() => {
 const canvas = $("pixel-world"), ctx = canvas.getContext("2d", {alpha: true});
 const land = [
  [[-168,70],[-140,72],[-124,58],[-128,49],[-116,31],[-99,16],[-83,8],[-78,23],[-61,47],[-82,56],[-92,71]],
  [[-81,12],[-62,10],[-47,-5],[-36,-9],[-46,-24],[-57,-39],[-69,-55],[-78,-22]],
  [[-17,36],[5,37],[35,30],[51,11],[40,-15],[20,-35],[9,-29],[-2,-4],[-17,15]],
  [[-10,36],[-8,59],[12,72],[30,70],[42,55],[37,37],[16,36]],
  [[30,72],[75,77],[135,67],[177,57],[148,44],[128,28],[111,5],[97,13],[77,7],[63,25],[38,35]],
  [[112,-11],[136,-10],[154,-25],[144,-39],[117,-35]],
  [[-54,59],[-43,60],[-19,79],[-42,83],[-61,75]],
  [[46,-13],[51,-16],[49,-26],[44,-25]]
 ];
 function inside(x,y,p) {let hit=false;for(let i=0,j=p.length-1;i<p.length;j=i++){const [a,b]=p[i],[c,d]=p[j];if((b>y)!==(d>y)&&x<(c-a)*(y-b)/(d-b)+a)hit=!hit;}return hit;}
 let phase=0,last=0;
 const reduced=matchMedia("(prefers-reduced-motion: reduce)").matches;
 function draw(){ctx.clearRect(0,0,240,240);const r=112;
  for(let y=-r;y<r;y+=3)for(let x=-r;x<r;x+=3){const z2=r*r-x*x-y*y;if(z2<0)continue;const z=Math.sqrt(z2),lat=Math.asin(-y/r)*180/Math.PI,lon=(Math.atan2(x,z)*180/Math.PI+phase+380)%360-180;
   const terrain=land.some(p=>inside(lon,lat,p));const light=Math.max(.15,(z*.75-x*.45-y*.35)/r);const noise=Math.sin(x*.1+y*.08)*Math.cos(x*.06-y*.1);
   let color;if(lat>70||lat< -72)color=light>.5?"#e9edc4":"#b3cd9a";else if(terrain)color=light>.8?"#c2ee83":light>.5?"#85bd60":light>.3?"#4c7e51":"#244b42";else color=light>.8?"#539993":light>.5?"#326e77":light>.3?"#254d61":"#1b303e";
   if(noise>.64&&light>.5)color=terrain?"#dbefb2":"#8dbab1";
   if(light>.7&&Math.sin(lon*.12+lat*.23)+Math.cos(lat*.18-lon*.08)>1.66)color="#e3e8c4";
   ctx.fillStyle=color;ctx.fillRect(x+120,y+120,3,3);
  }
 }
 function tick(time){if(time-last>160){phase+=.32;draw();last=time;}if(!document.hidden)requestAnimationFrame(tick);}
 draw();if(!reduced)requestAnimationFrame(tick);
 document.addEventListener("visibilitychange",()=>{if(!document.hidden&&!reduced)requestAnimationFrame(tick);});
})();

// Quick comparison of two saved AgentGuard reports.
(() => {
 const section = document.createElement("section");
 section.className = "panel";
 section.style.padding = "20px";
 section.innerHTML = `
  <h3>REPORT COMPARISON</h3>
  <p>Select two saved JSON reports to compare their check results.</p>
  <input type="file" id="compare-reports" accept=".json" multiple>
  <div id="compare-output" role="status" aria-live="polite"></div>`;
 document.querySelector(".workspace").after(section);

 section.querySelector("input").addEventListener("change", async event => {
  const output = section.querySelector("#compare-output");
  output.textContent = "";
  try {
   const files = [...event.target.files];
   if (files.length !== 2) throw Error("Select exactly two reports.");
   const reports = await Promise.all(files.map(async file => {
    if (file.size > 262144) throw Error("Report exceeds 256 KiB.");
    const report = JSON.parse(await file.text());
    if (report.schema_version !== 1 || !Array.isArray(report.cases))
     throw Error("Invalid or unsupported report.");
    return report;
   }));
   const checks = report => new Map(report.cases.flatMap(c =>
    c.checks.map(k => [c.case_id + "/" + k.check_id, k.status])));
   const before = checks(reports[0]), after = checks(reports[1]);
   let changes = [];
   for (const [id, status] of before) {
    if (!after.has(id)) changes.push(id + ": REMOVED");
    else if (after.get(id) !== status)
     changes.push(id + ": " + status + " → " + after.get(id));
   }
   for (const [id, status] of after)
    if (!before.has(id)) changes.push(id + ": ADDED (" + status + ")");
   output.textContent = changes.length ? changes.join(" | ") : "No check changes detected.";
  } catch (error) {
   output.textContent = "Comparison rejected: " + error.message;
  }
 });
})();
