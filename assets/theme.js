(function(){var r=document.documentElement;r.classList.add("js");
var b=document.querySelector("[data-theme-toggle]");
if(b)b.addEventListener("click",function(){var cur=r.dataset.theme||(matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light"),n=cur==="dark"?"light":"dark";r.dataset.theme=n;try{localStorage.setItem("theme",n)}catch(_){}});
var h=document.querySelector(".top");
if(h){var on=false,tick=false;
var set=function(){tick=false;var y=window.scrollY||0;if(!on&&y>60){on=true;h.setAttribute("data-compact","")}else if(on&&y<8){on=false;h.removeAttribute("data-compact");h.removeAttribute("data-open")}};
addEventListener("scroll",function(){if(!tick){tick=true;requestAnimationFrame(set)}},{passive:true});set();
var nt=h.querySelector("[data-nav-toggle]");
if(nt){h.addEventListener("keydown",function(e){if(e.key==="Escape"&&h.hasAttribute("data-open")){h.removeAttribute("data-open");nt.setAttribute("aria-expanded","false");nt.focus()}})}
if(nt)nt.addEventListener("click",function(){var o=h.hasAttribute("data-open");o?h.removeAttribute("data-open"):h.setAttribute("data-open","");nt.setAttribute("aria-expanded",String(!o))});}
var tt=document.querySelector("[data-totop]");
if(tt){var sh=false,tk=false,st=function(){tk=false;var v=(window.scrollY||0)>700;if(v!==sh){sh=v;v?tt.setAttribute("data-show",""):tt.removeAttribute("data-show")}};addEventListener("scroll",function(){if(!tk){tk=true;requestAnimationFrame(st)}},{passive:true});st();tt.addEventListener("click",function(e){e.preventDefault();scrollTo({top:0,behavior:matchMedia("(prefers-reduced-motion: reduce)").matches?"auto":"smooth"})})}
var d=document.querySelector("details.lang");
if(d){document.addEventListener("click",function(e){if(d.open&&!d.contains(e.target))d.open=false});d.addEventListener("focusout",function(e){if(d.open&&e.relatedTarget&&!d.contains(e.relatedTarget))d.open=false});d.addEventListener("keydown",function(e){if(e.key==="Escape"&&d.open){d.open=false;d.querySelector("summary").focus()}})}
})();
