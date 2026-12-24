document.querySelectorAll('.diagram img').forEach(image => {
  const frame = image.parentElement;
  const button = document.createElement('button');
  button.title = image.closest('article').lang === 'zh-CN' ? '点按放大或还原' : 'Zoom in or out';
  button.setAttribute('aria-pressed', 'false');
  image.replaceWith(button);
  button.append(image);
  button.addEventListener('click', event => {
    const position = event.detail ? event.offsetX / image.clientWidth : 0.5;
    button.setAttribute('aria-pressed', String(button.getAttribute('aria-pressed') !== 'true'));
    frame.scrollLeft = position * button.offsetWidth - frame.clientWidth / 2;
  });
});

document.querySelectorAll('.go-figure .inspect').forEach(box => {
  const results = JSON.parse(document.getElementById('rounds').textContent);
  const zh = box.closest('article').lang === 'zh-CN';
  const tag=box.querySelector('output'), labels=tag.querySelectorAll('strong'), dots=tag.querySelectorAll('i');
  const title=tag.querySelector('b');
  let n=100;
  function display(index) {
    n=Math.round(Math.max(0,Math.min(300,index)));
    const wins=results.map(series=>series[n]);
    box.setAttribute('aria-valuenow',String(n));
    box.setAttribute('aria-valuetext',zh ? '第 '+n+' 轮，Astra 6.3 赢了 '+wins[0]+' 盘，Astra 6.2 赢了 '+wins[1]+' 盘' : 'Iteration '+n+', Astra 6.3 won '+wins[0]+' of 32, Astra 6.2 won '+wins[1]+' of 32');
    tag.hidden=false;
    tag.style.left=(100*n/300)+'%';
    tag.classList.toggle('flip',n>150);
    title.textContent=zh?'第 '+n+' 轮':'Iteration '+n;
    wins.forEach((w,i)=>{labels[i].textContent=w+'/32';dots[i].style.top=(100-100*w/32)+'%';});
  }
  const locate=e=>{const r=box.getBoundingClientRect();display((e.clientX-r.left)*300/r.width);};
  box.addEventListener('pointermove',locate);
  box.addEventListener('pointerdown',locate);
  box.addEventListener('pointerleave',e=>{if(e.pointerType!=='touch')tag.hidden=true;});
  box.addEventListener('focus',()=>display(n));
  box.addEventListener('blur',()=>{tag.hidden=true;});
  box.addEventListener('keydown',e=>{
    if(e.key==='Escape'){tag.hidden=true;return;}
    const targets={ArrowLeft:n-1,ArrowDown:n-1,ArrowRight:n+1,ArrowUp:n+1,PageUp:n+10,PageDown:n-10,Home:0,End:300};
    if(Object.hasOwn(targets,e.key)){e.preventDefault();display(targets[e.key]);}
  });
});
