/* Food Factor — shared site behaviour. No dependencies. */
(function () {
  var CALENDLY_URL = 'https://calendly.com/tush-pingle/30min';
  document.documentElement.classList.remove('no-js');

  // Nav background on scroll (pages with a dark hero start transparent)
  var nav = document.getElementById('nav');
  if (nav) {
    var onScroll = function () { nav.classList.toggle('scrolled', window.scrollY > 50); };
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
  }

  // Mobile menu
  var btn = document.getElementById('menuBtn');
  var menu = document.getElementById('mobileMenu');
  if (btn && menu) {
    btn.addEventListener('click', function () {
      var open = menu.classList.toggle('open');
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
      document.body.style.overflow = open ? 'hidden' : '';
    });
    menu.addEventListener('click', function (e) {
      if (e.target.tagName === 'A') { menu.classList.remove('open'); document.body.style.overflow = ''; }
    });
  }

  // Reveal on scroll
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, { threshold: 0.12, rootMargin: '0px 0px -60px 0px' });
    document.querySelectorAll('.reveal').forEach(function (el) { io.observe(el); });
  } else {
    document.querySelectorAll('.reveal').forEach(function (el) { el.classList.add('in'); });
  }

  // Booking modal: short intake, then hand off to Calendly with fields prefilled
  var modal = document.getElementById('modal');
  window.openModal = function (e) {
    if (!modal) return; // no modal on this page: let the link navigate
    if (e) e.preventDefault();
    modal.classList.add('open');
    document.body.style.overflow = 'hidden';
    var first = modal.querySelector('input');
    if (first) setTimeout(function () { first.focus(); }, 50);
  };
  window.closeModal = function () {
    if (!modal) return;
    modal.classList.remove('open');
    document.body.style.overflow = '';
  };
  if (modal) {
    modal.addEventListener('click', function (e) { if (e.target === modal) window.closeModal(); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') window.closeModal(); });
    document.querySelectorAll('[data-book]').forEach(function (a) { a.addEventListener('click', window.openModal); });
  }
  var form = document.getElementById('leadForm');
  if (form) {
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var d = new FormData(form);
      var p = new URLSearchParams();
      p.set('name', d.get('name') || '');
      p.set('email', d.get('email') || '');
      p.set('a1', d.get('restaurant') || '');
      p.set('a2', d.get('role') || '');
      p.set('a3', d.get('pos') || '');
      window.location.href = CALENDLY_URL + '?' + p.toString();
    });
  }

  // Footer year
  var y = document.getElementById('year');
  if (y) y.textContent = new Date().getFullYear();
})();
