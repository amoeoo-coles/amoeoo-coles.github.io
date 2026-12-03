
(function(){
function preferred(){try{var t=localStorage.getItem('siteTheme');if(t==='light'||t==='dark')return t}catch(e){}return (window.matchMedia&&window.matchMedia('(prefers-color-scheme: dark)').matches)?'dark':'light';}
function apply(m){document.documentElement.setAttribute('data-theme',m);document.documentElement.style.colorScheme=m;var b=document.getElementById('tt-btn');if(b){b.textContent=m==='dark'?'Light':'Dark';}}
var w=document.createElement('div');w.id='tt-wrap';w.style.cssText='display:flex;justify-content:flex-end;gap:8px;margin-bottom:8px';
var btn=document.createElement('button');btn.id='tt-btn';btn.type='button';btn.style.cssText='font:600 12px system-ui;padding:6px 12px;border-radius:999px;border:1px solid var(--line,#334155);background:var(--card);color:var(--ink);cursor:pointer';
btn.onclick=function(){var m=preferred()==='dark'?'light':'dark';try{localStorage.setItem('siteTheme',m)}catch(e){}apply(m);};
w.appendChild(btn);document.body.insertBefore(w,document.body.firstChild);apply(preferred());
})();
