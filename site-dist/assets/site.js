{
const root = document.documentElement;
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
const $ = (s, c = document) => c.querySelector(s);
const $$ = (s, c = document) => [...c.querySelectorAll(s)];
const esc = s => s.replace(/[&<>"']/g, c => '&#' + c.charCodeAt(0) + ';');

/* images: graceful placeholder when a photo can't load */
$$('.img > img').forEach(img => {
  const fail = () => {
    if (img.dataset.fb && img.getAttribute('src') !== img.dataset.fb) { img.src = img.dataset.fb; return; }
    img.parentElement.classList.add('noimg'); img.remove();
  };
  if (img.complete && img.naturalWidth === 0 && img.getAttribute('src')) fail();
  img.addEventListener('error', fail);
});

/* header + full-screen menu */
const hdr = $('.hdr');
const onScroll = () => hdr.classList.toggle('solid', scrollY > 40);
addEventListener('scroll', onScroll, { passive: true }); onScroll();
const burger = $('.burger');
const setMenu = open => {
  root.classList.toggle('menu-open', open);
  burger.setAttribute('aria-expanded', open);
  burger.querySelector('span').textContent = open ? 'Закрыть' : 'Меню';
  if (window.lenis) open ? lenis.stop() : lenis.start();
};
burger.addEventListener('click', () => setMenu(!root.classList.contains('menu-open')));
addEventListener('keydown', e => { if (e.key === 'Escape') setMenu(false); });

/* forms → Cloudflare Worker → Telegram + e-mail */
const LEAD_URLS = ['https://api.botanica.moscow/', 'https://botanica-leads.mishazeus1.workers.dev/'];
$$('form.form').forEach(f => f.addEventListener('submit', async e => {
  e.preventDefault();
  if (f.classList.contains('busy') || !f.reportValidity()) return;
  const data = Object.fromEntries(new FormData(f));
  data.kind = f.dataset.kind; data.page = location.pathname;
  const btn = f.querySelector('button[type=submit]');
  f.classList.add('busy'); f.classList.remove('fail'); if (btn) btn.disabled = true;
  let ok = false;
  for (const u of LEAD_URLS) {
    try {
      const r = await fetch(u, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data) });
      if (r.ok || r.status === 429) { ok = r.ok; break; }
    } catch (_) { /* try next endpoint */ }
  }
  f.classList.remove('busy'); if (btn) btn.disabled = false;
  if (ok) { f.classList.add('sent'); f.reset(); } else f.classList.add('fail');
}));

/* menu: delivery-app style — chips, search, dish card */
const ym = $('.ym');
if (ym) {
  const chips = $$('.ym-chips a', ym), cats = $$('.ym-cat', ym), bar = $('.ym-bar', ym);
  const setOn = id => chips.forEach(a => { const on = a.getAttribute('href') === '#' + id; a.classList.toggle('on', on);
    if (on) { const c = a.parentElement; c.scrollTo({ left: a.offsetLeft - c.clientWidth / 2 + a.clientWidth / 2, behavior: 'smooth' }); } });
  let lock = 0;
  chips.forEach(a => a.addEventListener('click', e => {
    e.preventDefault(); const t = $(a.getAttribute('href')); if (!t) return;
    setOn(t.id); lock = Date.now();
    const y = t.getBoundingClientRect().top + scrollY - 76 - bar.offsetHeight - 8;
    window.lenis ? lenis.scrollTo(y, { duration: 1 }) : scrollTo({ top: y, behavior: 'smooth' });
  }));
  const spy = () => { if (Date.now() - lock < 1200) return;
    const line = 76 + bar.offsetHeight + 40; let cur = cats[0];
    cats.forEach(c => { if (!c.classList.contains('hide') && c.getBoundingClientRect().top <= line) cur = c; });
    cur && !$('.ym-chips a.on[href="#' + cur.id + '"]', ym) && setOn(cur.id); };
  addEventListener('scroll', spy, { passive: true });

  const q = $('.ym-search input', ym), empty = $('.ym-empty', ym);
  q.addEventListener('input', () => {
    const v = q.value.trim().toLowerCase(); let any = false;
    cats.forEach(c => { let n = 0;
      $$('[data-q]', c).forEach(d => { const ok = !v || d.dataset.q.includes(v); d.classList.toggle('hide', !ok); n += ok; });
      c.classList.toggle('hide', !n); any = any || n > 0;
      const chip = $('.ym-chips a[href="#' + c.id + '"]', ym); chip && chip.classList.toggle('hide', !n); });
    empty.hidden = any;
    window.ScrollTrigger && ScrollTrigger.refresh();
  });

  const m = $('.ym-modal', ym), box = $('.ym-box', m), mi = $('.ym-img', m);
  let last = null;
  const openD = d => { last = d;
    $('h3', m).textContent = d.dataset.name; $('.ym-d', m).textContent = d.dataset.desc || '';
    $('.ym-in .mc-tag', m).textContent = d.dataset.tag || ''; $('.ym-row .mc-p', m).textContent = d.dataset.price;
    mi.innerHTML = d.dataset.img ? '<img src="' + d.dataset.img + '" alt="' + esc(d.dataset.name) + '">' : '';
    box.classList.toggle('noimg', !d.dataset.img);
    m.hidden = false; window.lenis && lenis.stop(); $('.ym-x', m).focus(); };
  const closeD = () => { m.hidden = true; window.lenis && lenis.start(); last && last.focus(); };
  $$('.mc', ym).forEach(d => { d.addEventListener('click', () => openD(d));
    d.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); openD(d); } }); });
  $('.ym-x', m).addEventListener('click', closeD);
  m.addEventListener('click', e => { if (e.target === m) closeD(); });
  document.addEventListener('keydown', e => { if (!m.hidden && e.key === 'Escape') closeD(); });
}

/* gallery filters */
$$('.gfil button').forEach(b => b.addEventListener('click', () => {
  $$('.gfil button').forEach(x => x.classList.toggle('on', x === b));
  const k = b.dataset.f;
  const figs = $$('.gal figure'), apply = () => {
    figs.forEach(fg => fg.classList.toggle('hide', k !== 'all' && fg.dataset.c !== k));
    window.ScrollTrigger && ScrollTrigger.refresh();
  };
  if (window.gsap) {
    gsap.to('.gal', { opacity: 0, y: 10, duration: .25, ease: 'power2.in', onComplete: () => {
      apply(); gsap.set(figs, { opacity: 1, y: 0 });
      gsap.fromTo('.gal', { opacity: 0, y: 10 }, { opacity: 1, y: 0, duration: .5, ease: 'power2.out' });
      gsap.fromTo($$('.gal figure:not(.hide)').slice(0, 9), { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: .6, stagger: .05, ease: 'power3.out' });
    } });
  } else apply();
}));

/* gallery lightbox */
const lb = $('.lb');
if (lb) {
  const li = lb.querySelector('img'), lp = lb.querySelector('p');
  let cur = 0, list = [], last = null;
  const vis = () => $$('.gal figure').filter(f => !f.classList.contains('hide'));
  const show = i => { list = vis(); cur = (i + list.length) % list.length; const f = list[cur];
    li.src = f.dataset.full; li.alt = f.querySelector('figcaption').textContent; lp.textContent = li.alt; };
  const open = f => { last = f; list = vis(); show(list.indexOf(f)); lb.hidden = false; window.lenis && lenis.stop(); lb.querySelector('.lb-x').focus(); };
  const close = () => { lb.hidden = true; window.lenis && lenis.start(); last && last.focus(); };
  $$('.gal figure').forEach(f => { f.addEventListener('click', () => open(f));
    f.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); open(f); } }); });
  lb.querySelector('.lb-x').addEventListener('click', close);
  lb.querySelector('.lb-p').addEventListener('click', () => show(cur - 1));
  lb.querySelector('.lb-n').addEventListener('click', () => show(cur + 1));
  lb.addEventListener('click', e => { if (e.target === lb) close(); });
  document.addEventListener('keydown', e => { if (lb.hidden) return;
    if (e.key === 'Escape') close(); if (e.key === 'ArrowLeft') show(cur - 1); if (e.key === 'ArrowRight') show(cur + 1); });
}

/* videos play only while visible */
const vio = new IntersectionObserver(es => es.forEach(e => { const v = e.target; if (e.isIntersecting && !reduce) { v.muted = true; v.play().catch(() => {}); } else v.pause(); }), { threshold: .15 });
$$('video[data-inview]').forEach(v => vio.observe(v));
/* page-hero loops */
$$('video[data-loop]').forEach(v => { v.muted = true; v.play().catch(() => {}); });

if (reduce || !window.gsap) {
  root.classList.remove('js');
  $('.pre')?.remove();
} else {
  gsap.registerPlugin(ScrollTrigger);
  let lenis = null;
  if (window.Lenis) {
    lenis = window.lenis = new Lenis({ duration: 1.15, easing: t => Math.min(1, 1.001 - Math.pow(2, -10 * t)) });
    lenis.on('scroll', ScrollTrigger.update);
    gsap.ticker.add(t => lenis.raf(t * 1000));
    gsap.ticker.lagSmoothing(0);
    $$('a[href^="#"]').forEach(a => a.addEventListener('click', e => {
      const id = a.getAttribute('href'); if (id.length < 2) return;
      const t = $(id); if (!t) return;
      e.preventDefault(); lenis.scrollTo(t, { offset: -150 });
    }));
  }

  const splitLetters = el => { const t = el.textContent; el.textContent = ''; [...t].forEach(ch => { const s = document.createElement('span'); s.textContent = ch; el.appendChild(s); }); return [...el.children]; };
  const splitWords = el => { el.innerHTML = el.textContent.trim().split(/\s+/).map(w => `<span class="w-mask"><span>${esc(w)}</span></span>`).join(' '); return $$('.w-mask>span', el); };

  /* HOME: preloader → hero */
  const pre = $('.pre');
  if (pre) {
    lenis && lenis.stop();
    const preL = $$('.pre-name path'), titleL = $$('.hero-title svg path');
    gsap.set([...preL, ...titleL], { yPercent: 130 });
    gsap.set(['.pre-name svg', '.hero-title svg'], { visibility: 'visible' });
    const count = $('.pre-count'), n = { v: 0 };
    gsap.timeline({ defaults: { ease: 'expo.out' } })
      .to(preL, { yPercent: 0, duration: 1.1, stagger: .05 })
      .to(n, { v: 100, duration: 1.4, ease: 'power2.inOut', onUpdate: () => count.textContent = Math.round(n.v) }, 0)
      .to('.pre-line', { scaleX: 1, duration: 1.4, ease: 'power2.inOut' }, 0)
      .to(preL, { yPercent: -130, duration: .7, stagger: .03, ease: 'expo.in' }, '+=.1')
      .to(pre, { clipPath: 'inset(0 0 100% 0)', duration: 1, ease: 'expo.inOut' }, '-=.25')
      .set(pre, { display: 'none' })
      .to('.hero .img img', { scale: 1, duration: 2.4 }, '-=.8')
      .to(titleL, { yPercent: 0, duration: 1.3, stagger: .05 }, '<.1')
      .to('.fade', { opacity: 1, y: 0, duration: 1, stagger: .08 }, '<.4')
      .add(() => lenis && lenis.start());
    gsap.to('.hero .img', { yPercent: 18, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true } });
    gsap.to('.hero-in', { yPercent: -30, opacity: 0, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom 30%', scrub: true } });
  }

  /* INNER: page hero */
  const ph = $('.phero');
  if (ph) {
    const words = splitWords($('h1', ph));
    gsap.set(words, { yPercent: 110 });
    gsap.timeline({ defaults: { ease: 'expo.out' } })
      .to($('.img>*', ph), { scale: 1, duration: 2.2 })
      .to(words, { yPercent: 0, duration: 1.2, stagger: .06 }, .1)
      .to($$('.fade', ph), { opacity: 1, y: 0, duration: 1, stagger: .08 }, .5);
    gsap.to($('.img', ph), { yPercent: 16, ease: 'none', scrollTrigger: { trigger: ph, start: 'top top', end: 'bottom top', scrub: true } });
  }

  /* HOME: scroll-driven video tour */
  const tour = $('.tour');
  if (tour) {
    const video = $('#tourVideo');
    const vsrc = innerWidth < 760 ? video.dataset.srcSm : video.dataset.src;
    video.src = vsrc;
    video.load();
    /* some hosts (Replit static) ignore Range requests, so the video is not seekable;
       load it fully into a blob — blob URLs are always seekable */
    fetch(vsrc).then(r => r.ok ? r.blob() : Promise.reject()).then(b => {
      const t = video.currentTime;
      video.src = URL.createObjectURL(b);
      video.addEventListener('loadedmetadata', () => { video.currentTime = t; ScrollTrigger.refresh(); }, { once: true });
    }).catch(() => {});
    const D = +tour.dataset.duration;
    const caps = $$('.cap', tour), chaps = $$('.chap li', tour);
    const times = caps.map(c => +c.dataset.t), N = caps.length;
    const setChap = t => { let i = 0; times.forEach((x, k) => { if (t >= x) i = k; }); chaps.forEach((c, k) => c.classList.toggle('on', k === i)); };
    setChap(0);
    addEventListener('touchstart', () => { const p = video.play(); if (p) p.then(() => video.pause()).catch(() => {}); }, { once: true, passive: true });
    video.addEventListener('loadedmetadata', () => ScrollTrigger.refresh());
    const vt = { t: 0 };
    const tl = gsap.timeline({ defaults: { ease: 'none' }, scrollTrigger: {
      trigger: tour, start: 'top top', end: () => '+=' + innerHeight * 6, pin: true, scrub: .6, anticipatePin: 1,
      onUpdate: self => gsap.set('.tour-prog', { scaleX: self.progress })
    } });
    tl.to(vt, { t: D, duration: D, onUpdate: () => {
      setChap(vt.t);
      const d = video.duration || D;
      if (video.readyState >= 1) video.currentTime = Math.min(d - .05, vt.t * (d / D));
    } }, 0);
    caps.forEach((cap, i) => {
      const a = times[i], b = i < N - 1 ? times[i + 1] : D;
      tl.fromTo(cap, { opacity: 0, y: 50 }, { opacity: 1, y: 0, duration: Math.min(1.2, (b - a) * .25), ease: 'power2.out' }, a + .2);
      if (i < N - 1) tl.to(cap, { opacity: 0, y: -40, duration: .8, ease: 'power2.in' }, b - 1);
    });
  }

  /* chef backdrop: slow parallax */
  /* chef story: pinned scene — the street opens up, then the text arrives */
  const cs = $('.chef-story');
  if (cs) {
    const bg = $('.chef-bg', cs), sh = $('.story-shade', cs), ps = $$('.story-txt p', cs), q = $('blockquote', cs), cap = $('.chef-place', cs);
    const word = $('.story-word', cs), veil = $('.story-mask', cs), hint = $('.story-hint', cs);
    if (reduce) { veil.style.display = 'none'; hint.style.display = 'none'; }
    else {
      const ready = document.fonts ? document.fonts.ready : Promise.resolve();
      ready.then(() => {
        // straight zoom from the centre of the word, then the veil dissolves into the street
        let ox = 800, oy = 420;
        try { const bb = word.getBBox(); ox = bb.x + bb.width / 2; oy = bb.y + bb.height / 2; } catch (err) {}
        const zoom = (tl, d) => tl
          .to(hint, { opacity: 0, y: -20, duration: .25 * d }, 0)
          .to(word, { scale: 9, svgOrigin: ox + ' ' + oy, duration: d, ease: 'power2.in' }, 0)
          .to(veil, { autoAlpha: 0, duration: .45 * d, ease: 'power1.in' }, .55 * d)
          .fromTo(bg, { scale: 1.25 }, { scale: 1, duration: d, ease: 'power2.out' }, 0);
        const mm = gsap.matchMedia();
        mm.add('(min-width: 901px)', () => {
          cs.classList.add('is-pinned');
          gsap.set(sh, { opacity: 0 }); gsap.set([...ps, q], { opacity: 0, y: 46, filter: 'blur(8px)' }); gsap.set(cap, { opacity: 0 });
          const tl = gsap.timeline({ scrollTrigger: { trigger: cs, start: 'top top', end: '+=230%', pin: true, scrub: 1, anticipatePin: 1 } });
          zoom(tl, 1.3);
          tl.to(sh, { opacity: 1, duration: .5 })
            .to(ps, { opacity: 1, y: 0, filter: 'blur(0px)', duration: .6, stagger: .35, ease: 'power2.out' })
            .to(q, { opacity: 1, y: 0, filter: 'blur(0px)', duration: .7, ease: 'power2.out' }, '-=.15')
            .to(cap, { opacity: 1, duration: .3 })
            .to({}, { duration: .5 });
          return () => cs.classList.remove('is-pinned');
        });
        mm.add('(max-width: 900px)', () => {
          const tl = gsap.timeline({ scrollTrigger: { trigger: cs, start: 'top top', end: '+=60%', scrub: 1 } });
          zoom(tl, 1);
          [...ps, q].forEach(el => gsap.fromTo(el, { opacity: 0, y: 40, filter: 'blur(6px)' },
            { opacity: 1, y: 0, filter: 'blur(0px)', duration: .9, ease: 'power2.out', scrollTrigger: { trigger: el, start: 'top 85%' } }));
        });
        ScrollTrigger.refresh();
      });
    }
  }

  /* skip the tour: short wine curtain, jump past the pinned video */
  $$('[data-skip]').forEach(btn => btn.addEventListener('click', () => {
    const t = $('.tour'); if (!t) return;
    const wrap = t.parentElement.classList.contains('pin-spacer') ? t.parentElement : t;
    const next = wrap.nextElementSibling;
    const y = next ? next.getBoundingClientRect().top + scrollY : wrap.getBoundingClientRect().bottom + scrollY;
    const jump = () => window.lenis ? lenis.scrollTo(y, { immediate: true, force: true }) : scrollTo(0, y);
    if (reduce) { jump(); return; }
    let c = $('.skip-curtain'); if (!c) { c = document.createElement('div'); c.className = 'skip-curtain'; document.body.appendChild(c); }
    gsap.timeline().to(c, { opacity: 1, duration: .35, ease: 'power2.in' }).add(jump).to(c, { opacity: 0, duration: .6, ease: 'power2.out', delay: .05 });
  }));

  /* prose: words light up while scrolling */
  $$('[data-words]').forEach(el => {
    el.innerHTML = el.textContent.trim().split(/\s+/).map(w => `<span class="w">${esc(w)}</span>`).join(' ');
    gsap.to($$('.w', el), { opacity: 1, stagger: .1, ease: 'none', scrollTrigger: { trigger: el, start: 'top 80%', end: 'bottom 50%', scrub: true } });
  });

  /* counters */
  $$('[data-count]').forEach(el => {
    const o = { v: 0 };
    gsap.to(o, { v: +el.dataset.count, duration: 2, ease: 'power3.out', onUpdate: () => el.textContent = Math.round(o.v), scrollTrigger: { trigger: el, start: 'top 88%', once: true } });
  });

  /* generic reveals, batched */
  ScrollTrigger.batch('[data-rv]', { start: 'top 88%', once: true,
    onEnter: els => gsap.to(els, { opacity: 1, y: 0, duration: 1.1, stagger: .1, ease: 'expo.out' }) });

  /* gallery: calm staggered reveal */
  if ($('.gal')) {
    gsap.set('.gal figure', { opacity: 0, y: 36 });
    ScrollTrigger.batch('.gal figure', { start: 'top 92%', once: true,
      onEnter: els => gsap.to(els, { opacity: 1, y: 0, duration: 1, stagger: .08, ease: 'power3.out' }) });
  }

  /* photo curtains + inner parallax */
  $$('.ph').forEach((p, i) => {
    const img = $('img,video', p);
    gsap.timeline({ scrollTrigger: { trigger: p, start: 'top 90%' } })
      .to(p, { clipPath: 'inset(0% 0 0 0)', duration: 1.4, ease: 'expo.inOut', delay: (i % 3) * .1 })
      .to(img, { scale: 1, duration: 1.8, ease: 'expo.out' }, '<.2');
  });

  /* CTA */
  if ($('.cta')) {
    gsap.from('.cta h2', { yPercent: 30, opacity: 0, duration: 1.4, ease: 'expo.out', scrollTrigger: { trigger: '.cta', start: 'top 75%' } });
    gsap.fromTo('.marq', { xPercent: 0 }, { xPercent: -30, ease: 'none', scrollTrigger: { trigger: '.cta', start: 'top bottom', end: 'bottom top', scrub: true } });
  }

  /* magnetic buttons */
  if (matchMedia('(hover:hover)').matches) {
    $$('[data-magnet]').forEach(b => {
      const xTo = gsap.quickTo(b, 'x', { duration: .5, ease: 'power3' }), yTo = gsap.quickTo(b, 'y', { duration: .5, ease: 'power3' });
      b.addEventListener('mousemove', e => { const r = b.getBoundingClientRect(); xTo((e.clientX - r.left - r.width / 2) * .25); yTo((e.clientY - r.top - r.height / 2) * .35); });
      b.addEventListener('mouseleave', () => { xTo(0); yTo(0); });
    });
  }
  addEventListener('load', () => ScrollTrigger.refresh());
}
}
