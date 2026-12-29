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
  const stage = document.querySelector('.hero-stage');
  const layers = [...stage.querySelectorAll('.hero-layer')];
  let heroVisible = true;
  let pointerX = 0, pointerY = 0, smoothX = 0, smoothY = 0, motionFrame = 0;
  const confetti = stage.querySelector('.hero-confetti');
  // Ogni frammento è un elemento indipendente, con un ritmo ripetibile.
  let seed = 41;
  function random() {
    seed = (seed * 1664525 + 1013904223) >>> 0;
    return seed / 4294967296;
  }
  for (let i = 0; i < 38; i++) {
    const piece = document.createElement('i');
    const side = i % 2 ? 1 : -1;
    const x = side < 0 ? 2 + random() * 28 : 70 + random() * 28;
    const colors = ['#e4ad55', '#f8d78e', '#b95e54', '#75a69c'];
    piece.style.cssText = '--x:' + x + '%;--y:' + (4 + random() * 90) +
      '%;--size:' + (3 + random() * 7) + 'px;--angle:' + (random() * 180) +
      'deg;--color:' + colors[i % colors.length] + ';--duration:' +
      (3 + random() * 4) + 's;--delay:-' + (random() * 5) + 's';
    confetti.append(piece);
  }
  function clearMotion() {
    for (const layer of layers) {
      layer.style.removeProperty('--layer-x');
      layer.style.removeProperty('--layer-y');
    }
    for (const key of ['--sky-x','--sky-y','--title-y','--title-opacity']) stage.style.removeProperty(key);
  }
  function renderMotion() {
    motionFrame = 0;
    if (reduced.matches || !heroVisible) {
      clearMotion(); return;
    }
    const rect = hero.getBoundingClientRect();
    const progress = Math.max(0, Math.min(1, -rect.top / Math.max(1, rect.height - stage.offsetHeight)));
    smoothX += (pointerX - smoothX) * .12;
    smoothY += (pointerY - smoothY) * .12;
    stage.style.setProperty('--sky-x', (-smoothX * 5) + 'px');
    stage.style.setProperty('--sky-y', (progress * 24 - smoothY * 5) + 'px');
    stage.style.setProperty('--title-y', (-progress * 65) + 'px');
    stage.style.setProperty('--title-opacity', String(1 - progress * .75));
    const depths = [-1.4, 1.8, -2.1, 2.1, 1.3];
    layers.forEach((layer, i) => {
      const depth = depths[i] || 1;
      layer.style.setProperty('--layer-x', (smoothX * 10 * depth) + 'px');
      layer.style.setProperty('--layer-y', (smoothY * 8 * depth + progress * 28 * depth) + 'px');
    });
    if (Math.abs(pointerX - smoothX) + Math.abs(pointerY - smoothY) > .003) scheduleMotion();
  }
  function scheduleMotion() {
    if (!motionFrame && !reduced.matches && heroVisible) motionFrame = requestAnimationFrame(renderMotion);
  }
  stage.addEventListener('pointermove', event => {
    if (event.pointerType !== 'mouse') return;
    const rect = stage.getBoundingClientRect();
    pointerX = (event.clientX - rect.left) / rect.width * 2 - 1;
    pointerY = (event.clientY - rect.top) / rect.height * 2 - 1;
    scheduleMotion();
  }, {passive:true});
  stage.addEventListener('pointerleave', () => { pointerX = 0; pointerY = 0; scheduleMotion(); });
  stage.addEventListener('pointerdown', event => {
    if (reduced.matches || event.target.closest('button, a')) return;
    const rect = stage.getBoundingClientRect();
    sky.burst(event.clientX - rect.left, event.clientY - rect.top);
  });
  window.addEventListener('scroll', scheduleMotion, {passive:true});
  window.addEventListener('resize', scheduleMotion, {passive:true});
  function syncSky() {
    if (heroVisible && !document.hidden && !reduced.matches && !document.getElementById('festa').open) sky.start();
    else sky.stop();
  }
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(([entry]) => {
      heroVisible = entry.isIntersecting; syncSky();
      if (heroVisible) scheduleMotion();
    }).observe(hero);
  }
  document.addEventListener('visibilitychange', syncSky);
  reduced.addEventListener('change', () => {
    syncSky();
    if (reduced.matches) {
      clearMotion();
      if (observer) observer.disconnect();
      scenes.forEach(scene => scene.classList.remove('viva'));
      document.documentElement.classList.remove('pronta');
    } else {
      document.documentElement.classList.add('pronta');
      if (!observer && 'IntersectionObserver' in window) location.reload();
      else if (observer) scenes.forEach(scene => observer.observe(scene));
      scheduleMotion();
    }
  });
  syncSky(); scheduleMotion();

  const dialog = document.getElementById('festa');
  const finale = fireworks(document.getElementById('fuochi'));
  let trigger = null;
  document.querySelectorAll('.celebrate, .clock-layer').forEach(button => {
    button.addEventListener('click', () => {
      if (typeof dialog.showModal !== 'function') return;
      trigger = button;
      dialog.showModal(); document.body.style.overflow = 'hidden';
      sky.stop(); finale.start();
      if (!reduced.matches) finale.burst(window.innerWidth / 2, window.innerHeight * .3);
    });
  });
  document.querySelector('.close').addEventListener('click', () => dialog.close());
  document.querySelector('.again').addEventListener('click', () => {
    if (!reduced.matches) {
      finale.burst(window.innerWidth * .25, window.innerHeight * .35);
      finale.burst(window.innerWidth * .75, window.innerHeight * .3);
    }
  });
  dialog.addEventListener('close', () => {
    finale.stop(); document.body.style.overflow = ''; syncSky(); if (trigger) trigger.focus();
  });
})();
