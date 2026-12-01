/* sort.js — sortable tables for the ACI Demo Guide WorkFlow page */
(function(){
  function val(tr, col){
    var cell=tr.cells[col];
    if(!cell) return '';
    return (cell.textContent||'').trim().toLowerCase();
  }
  function cmp(a,b,dir){
    var na=parseFloat(a.replace(/,/g,'')), nb=parseFloat(b.replace(/,/g,''));
    var aNum=!isNaN(na)&&/^[+-]?[0-9.,]+$/.test(a), bNum=!isNaN(nb)&&/^[+-]?[0-9.,]+$/.test(b);
    var r;
    if(aNum&&bNum) r=na-nb;
    else r=a<b?-1:a>b?1:0;
    return dir==='desc'?-r:r;
  }
  function mark(ths, col, dir){
    for(var i=0;i<ths.length;i++){
      ths[i].classList.toggle('on', i===col);
      var ar=ths[i].querySelector('.ar');
      if(!ar){ar=document.createElement('span');ar.className='ar';ths[i].appendChild(ar)}
      ar.textContent=i===col?(dir==='asc'?'▲':'▼'):'';
    }
  }
  function bind(table){
    var thead=table.tHead; if(!thead||!thead.rows[0]) return;
    var ths=thead.rows[0].cells;
    for(var i=0;i<ths.length;i++){
      (function(col){
        ths[col].addEventListener('click', function(){
          var dir=table.getAttribute('data-dir')==='asc'&&table.getAttribute('data-col')==String(col)?'desc':'asc';
          table.setAttribute('data-dir',dir);
          table.setAttribute('data-col',String(col));
          var tb=table.tBodies[0];
          var rows=[].slice.call(tb.rows);
          rows.sort(function(a,b){return cmp(val(a,col),val(b,col),dir)});
          rows.forEach(function(r){tb.appendChild(r)});
          mark(ths,col,dir);
        });
      })(i);
    }
  }
  function init(){
    document.querySelectorAll('table.sort').forEach(bind);
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
