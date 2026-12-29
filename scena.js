(() => {
  'use strict';
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
  const scenes = [...document.querySelectorAll('[data-reveal]')];
  let observer;
  if ('IntersectionObserver' in window && !reduced.matches) {
    // Come nel menù di Natale, l'entrata si inverte dal punto raggiunto
    // quando si torna verso l'alto.
    observer = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        const scene = entry.target;
        const wasVisible = scene.classList.contains('viva');
        if (entry.isIntersecting === wasVisible) return;
        scene.classList.toggle('viva', entry.isIntersecting);
        const image = scene.querySelector('.art img');
        image.getAnimations().forEach(animation => {
          if (!(animation instanceof CSSAnimation)) return;
          animation.playbackRate = entry.isIntersecting ? 1 : -1;
          animation.play();
        });
      });
    }, {rootMargin:'1000000px 0px -30% 0px', threshold:0});
    document.documentElement.classList.add('pronta');
    scenes.forEach(scene => observer.observe(scene));
  }

  // A small, resolution-aware particle renderer. Each instance owns its animation loop.
  function fireworks(canvas, ambient = false) {
    const ctx = canvas.getContext('2d');
    if (!ctx) return { start() {}, stop() {}, burst() {} };
    let width = 0, height = 0, frame = 0, running = false, last = 0, next = 0;
    let particles = [];
    const colors = ['#ffda88', '#fff1be', '#e7aa5b', '#e58971', '#a8d7ce'];
    function resize() {
      const rect = canvas.getBoundingClientRect();
      width = rect.width; height = rect.height;
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = Math.max(1, Math.round(width * dpr));
      canvas.height = Math.max(1, Math.round(height * dpr));
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }
    function burst(x, y, color) {
      if (!width || !height) return;
      const count = ambient ? 30 : 100;
      const shade = color || colors[Math.floor(Math.random() * colors.length)];
      const speed = Math.min(width, height) * (ambient ? .15 : .25);
      for (let i = 0; i < count; i++) {
        const angle = (i / count) * Math.PI * 2 + Math.random() * .035;
        const v = speed * (.35 + Math.random() * .65);
        particles.push({x, y, vx: Math.cos(angle) * v, vy: Math.sin(angle) * v,
          age: 0, life: .8 + Math.random() * 1.15, color: shade, size: .7 + Math.random() * 1.5});
      }
    }
    function tick(time) {
      if (!running) return;
      const dt = last ? Math.min((time - last) / 1000, .04) : .016;
      last = time;
      next -= dt;
      if (next <= 0) {
        const side = Math.random() < .5 ? .08 + Math.random() * .18 : .74 + Math.random() * .18;
        burst(width * (ambient ? side : .12 + Math.random() * .76),
          height * (.08 + Math.random() * (ambient ? .35 : .65)));
        next = ambient ? 2.8 + Math.random() * 3 : .28 + Math.random() * .7;
      }
      ctx.clearRect(0, 0, width, height);
      particles = particles.filter(p => p.age < p.life);
      for (const p of particles) {
        p.age += dt;
        const ox = p.x, oy = p.y;
        p.vx *= Math.pow(.40, dt); p.vy = p.vy * Math.pow(.40, dt) + 35 * dt;
        p.x += p.vx * dt; p.y += p.vy * dt;
        ctx.globalAlpha = Math.max(0, 1 - p.age / p.life);
        ctx.strokeStyle = p.color; ctx.fillStyle = p.color; ctx.lineWidth = p.size;
        ctx.beginPath(); ctx.moveTo(ox, oy); ctx.lineTo(p.x, p.y); ctx.stroke();
        ctx.beginPath(); ctx.arc(p.x, p.y, p.size * .65, 0, Math.PI * 2); ctx.fill();
      }
      ctx.globalAlpha = 1;
      frame = requestAnimationFrame(tick);
    }
    function start() {
      if (running) return;
      resize();
      if (reduced.matches) return;
      running = true; last = 0; next = ambient ? 1.8 : 0;
      frame = requestAnimationFrame(tick);
    }
    function stop() {
      running = false; cancelAnimationFrame(frame); particles = [];
      ctx.clearRect(0, 0, width, height);
    }
    window.addEventListener('resize', resize, {passive: true});
    return {start, stop, burst};
  }
  const sky = fireworks(document.getElementById('sky'), true);
  const hero = document.querySelector('.hero');
  let heroVisible = true;
  function syncSky() {
    if (heroVisible && !document.hidden && !reduced.matches) sky.start(); else sky.stop();
  }
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(([entry]) => { heroVisible = entry.isIntersecting; syncSky(); })
      .observe(hero);
  }
  document.addEventListener('visibilitychange', syncSky);
  reduced.addEventListener('change', () => {
    syncSky();
    if (reduced.matches) {
      if (observer) observer.disconnect();
      scenes.forEach(scene => scene.classList.remove('viva'));
      document.documentElement.classList.remove('pronta');
    } else {
      document.documentElement.classList.add('pronta');
      if (!observer && 'IntersectionObserver' in window) location.reload();
      else if (observer) scenes.forEach(scene => observer.observe(scene));
    }
  });
  syncSky();

  const dialog = document.getElementById('festa');
  const finale = fireworks(document.getElementById('fuochi'));
  const trigger = document.querySelector('.celebrate');
  trigger.addEventListener('click', () => {
    if (typeof dialog.showModal !== 'function') return;
    dialog.showModal(); document.body.style.overflow = 'hidden';
    sky.stop(); finale.start();
    if (!reduced.matches) finale.burst(window.innerWidth / 2, window.innerHeight * .3);
  });
  document.querySelector('.close').addEventListener('click', () => dialog.close());
  document.querySelector('.again').addEventListener('click', () => {
    if (!reduced.matches) {
      finale.burst(window.innerWidth * .25, window.innerHeight * .35);
      finale.burst(window.innerWidth * .75, window.innerHeight * .3);
    }
  });
  dialog.addEventListener('close', () => {
    finale.stop(); document.body.style.overflow = ''; syncSky(); trigger.focus();
  });
})();
