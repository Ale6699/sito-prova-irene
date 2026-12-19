(function () {
  // ---------- animazioni all'ingresso nel viewport (una sola volta) ----------
  var els = document.querySelectorAll('.anim');
  var startAnims = function () {
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
      });
    }, { threshold: 0.1 });
    els.forEach(function (el) { io.observe(el); });
  } else {
    els.forEach(function (el) { el.classList.add('in'); });
  }
  };

  // ---------- intro home: la nocciola che si apre ----------
  var root = document.documentElement;
  var intro = document.getElementById('intro');
  if (intro && root.classList.contains('intro-on')) {
    var ended = false;
    var finish = function () {
      if (ended) return;
      ended = true;
      root.classList.remove('intro-on');
      intro.remove();
      startAnims();
    };
    // parte quando le foto della nocciola sono pronte (al massimo dopo 1,5 s);
    // l'ultima animazione (introEnd) chiude l'overlay, il timeout è una rete di sicurezza
    var started = false;
    var go = function () {
      if (started) return;
      started = true;
      intro.classList.add('go');
      setTimeout(finish, 3700);
    };
    Promise.all([].map.call(intro.querySelectorAll('img'), function (i) {
      return i.decode ? i.decode().catch(function () {}) : null;
    })).then(go);
    setTimeout(go, 1500);
    intro.addEventListener('animationend', function (e) { if (e.target === intro && started) finish(); });
    // clic o tasto: salta l'intro
    var skip = function () {
      if (ended || intro.classList.contains('skip')) return;
      intro.classList.add('skip');
      setTimeout(finish, 350);
    };
    intro.addEventListener('click', skip);
    window.addEventListener('keydown', skip, { once: true });
  } else {
    startAnims();
  }

  // ---------- widget chat ----------
  var chat = document.getElementById('chat');
  if (chat) {
    var btn = chat.querySelector('.chat-btn');
    var pill = chat.querySelector('.chat-pill');
    var close = chat.querySelector('.chat-x');
    var time = chat.querySelector('.chat-time');
    var d = new Date();
    time.textContent = String(d.getHours()).padStart(2, '0') + ':' + String(d.getMinutes()).padStart(2, '0');

    var open = function () { chat.classList.add('open'); chat.classList.remove('pill'); };
    var shut = function () {
      chat.classList.remove('open');
      setTimeout(function () { chat.classList.add('pill'); }, 2500);
    };
    btn.addEventListener('click', function () { chat.classList.contains('open') ? shut() : open(); });
    pill.addEventListener('click', open);
    close.addEventListener('click', shut);

    // al primo accesso della sessione il popup si apre da solo
    var seen = false;
    try { seen = sessionStorage.getItem('gl_chat') === '1'; sessionStorage.setItem('gl_chat', '1'); } catch (e) {}
    // con l'intro della home in corso, il popup aspetta che la nocciola si sia aperta
    if (!seen) setTimeout(open, root.classList.contains('intro-on') ? 4200 : 800);
    else setTimeout(function () { chat.classList.add('pill'); }, 3000);
  }

  // ---------- form contatti ----------
  var form = document.getElementById('contact-form');
  if (form) {
    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var ok = true;
      form.querySelectorAll('[data-req]').forEach(function (f) {
        var inputs = f.querySelectorAll('input:not([type=checkbox]),textarea');
        var cb = f.querySelector('input[type=checkbox]');
        var bad = false;
        inputs.forEach(function (i) {
          if (!i.value.trim()) bad = true;
          if (i.type === 'email' && i.value && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(i.value)) bad = true;
        });
        if (cb && !cb.checked) bad = true;
        f.classList.toggle('invalid', bad);
        if (bad) ok = false;
      });
      if (!ok) return;
      form.style.display = 'none';
      document.getElementById('form-ok').style.display = 'block';
    });
  }
})();
