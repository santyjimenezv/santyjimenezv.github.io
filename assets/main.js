(function(){
  "use strict";
  // Theme toggle
  var root=document.documentElement, btn=document.getElementById("theme-btn");
  function stored(){try{return localStorage.getItem("theme")}catch(e){return null}}
  function apply(t){if(t==="light"){root.setAttribute("data-theme","light")}else{root.removeAttribute("data-theme")}
    var dark=t!=="light";
    if(btn){btn.textContent=dark?"\u2600":"\u263E";btn.setAttribute("aria-label",dark?"Switch to light theme":"Switch to dark theme")}}
  apply(stored());
  if(btn)btn.addEventListener("click",function(){
    var t=root.getAttribute("data-theme")==="light"?"dark":"light";apply(t);try{localStorage.setItem("theme",t)}catch(e){}});

  // Publication filters
  var chips=document.querySelectorAll(".chip"), search=document.getElementById("pub-search"),
      pubs=document.querySelectorAll(".pub"), groups=document.querySelectorAll(".year-group"),
      empty=document.getElementById("pub-empty"), count=document.getElementById("pub-count"), filter="all";
  function update(){
    var q=(search&&search.value||"").trim().toLowerCase(), shown=0;
    pubs.forEach(function(p){
      var okF=filter==="all"||(" "+p.dataset.tags+" ").indexOf(" "+filter+" ")>-1;
      var okQ=!q||p.textContent.toLowerCase().indexOf(q)>-1;
      var on=okF&&okQ;p.hidden=!on;if(on)shown++;});
    groups.forEach(function(g){g.hidden=!g.querySelector(".pub:not([hidden])")});
    if(empty)empty.style.display=shown?"none":"block";
    if(count)count.textContent=shown+" of "+pubs.length;
  }
  chips.forEach(function(c){c.addEventListener("click",function(){
    filter=c.dataset.filter;chips.forEach(function(o){o.setAttribute("aria-pressed",o===c?"true":"false")});update();});});
  if(search)search.addEventListener("input",update);
  update();

  // Active nav link
  var links=document.querySelectorAll(".nav ul a");
  if("IntersectionObserver" in window){
    var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){
      links.forEach(function(l){l.classList.toggle("active",l.getAttribute("href")==="#"+e.target.id)})}})},{rootMargin:"-45% 0px -50% 0px"});
    document.querySelectorAll("section[id]").forEach(function(s){io.observe(s)});
  }

  // Starfield in hero
  var cv=document.getElementById("stars");
  if(cv&&cv.getContext&&!window.matchMedia("(prefers-reduced-motion: reduce)").matches){
    var ctx=cv.getContext("2d"),stars=[],w,h,dpr=Math.min(window.devicePixelRatio||1,2);
    function size(){w=cv.offsetWidth;h=cv.offsetHeight;cv.width=w*dpr;cv.height=h*dpr;ctx.setTransform(dpr,0,0,dpr,0,0);
      stars=[];var n=Math.round(w*h/5000);for(var i=0;i<n;i++)stars.push({x:Math.random()*w,y:Math.random()*h,r:Math.random()*1.3+.2,p:Math.random()*6.28,s:.5+Math.random()*1.5});}
    function draw(t){ctx.clearRect(0,0,w,h);var col=getComputedStyle(root).getPropertyValue("--muted");
      ctx.fillStyle=col;stars.forEach(function(s){ctx.globalAlpha=.35+.45*Math.sin(s.p+t/1000*s.s);ctx.beginPath();ctx.arc(s.x,s.y,s.r,0,6.283);ctx.fill();});
      ctx.globalAlpha=1;requestAnimationFrame(draw);}
    size();window.addEventListener("resize",size);requestAnimationFrame(draw);
  }
})();
