function wilson(k,n){if(n===0)return null;let z=1.959963984540054,p=k/n,d=1+z*z/n,m=(p+z*z/(2*n))/d,h=z*Math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d;return [Math.max(0,m-h),Math.min(1,m+h)]}
function summarizeDemo(n,p,c){if(![n,p,c].every(Number.isSafeInteger)||n<0||p<0||c<0||c>p||p>n)return null;return {accuracy:n?c/n:null,coverage:n?p/n:null,selective:p?c/p:null,ci:wilson(c,n)}}
if(typeof module!=='undefined')module.exports={wilson,summarizeDemo};
if(typeof document!=='undefined'){
 const $=id=>document.getElementById(id);const fmt=x=>x===null?'未知':(100*x).toFixed(2)+'%';
 function update(){const v=summarizeDemo(+$("n").value,+$("p").value,+$("c").value);$("res").textContent=v?'端到端正确率 '+fmt(v.accuracy)+' · 覆盖率 '+fmt(v.coverage)+' · 已发布准确率 '+fmt(v.selective)+' · 95% Wilson '+(v.ci?v.ci.map(fmt).join(' — '):'未知'):'非法计数：要求 0 ≤ 正确 ≤ 发布 ≤ 计划';}
 for(const id of ['n','p','c'])$(id).addEventListener('input',update);update();
 $('search').addEventListener('input',e=>{const q=e.target.value.toLowerCase().trim();for(const section of document.querySelectorAll('article'))section.hidden=!!q&&!section.textContent.toLowerCase().includes(q);});
}
