/* Little Oat LLC — shared nav behavior (mobile toggle + dropdown accordions)
   plus privacy-first page-view tracking. */
(function () {
  var toggle = document.querySelector('.nav-toggle');
  var menu   = document.getElementById('site-menu');

  if (toggle && menu) {
    toggle.addEventListener('click', function () {
      var open = menu.classList.toggle('open');
      toggle.setAttribute('aria-expanded', String(open));
    });
  }

  /* On mobile, tapping a dropdown's top-level label opens/closes it
     instead of navigating (desktop uses hover). */
  var mq = window.matchMedia('(max-width: 820px)');
  document.querySelectorAll('.nav-menu > li.has-dropdown > a').forEach(function (link) {
    link.addEventListener('click', function (e) {
      if (!mq.matches) return;            // desktop: follow the link
      e.preventDefault();
      link.parentElement.classList.toggle('open');
    });
  });

  /* ---- Blog "Listen" button ----
     Plays the recording of a post (read aloud by Wren). The audio file is
     only fetched when someone presses the button. */
  document.querySelectorAll('.blog-listen').forEach(function (box) {
    var btn   = box.querySelector('[data-listen]');
    var audio = box.querySelector('audio');
    var label = box.querySelector('.listen-label');
    var meta  = box.querySelector('.listen-meta');
    var again = box.querySelector('[data-restart]');
    if (!btn || !audio) return;

    function clock(s) {
      s = Math.max(0, Math.floor(s || 0));
      return Math.floor(s / 60) + ':' + ('0' + (s % 60)).slice(-2);
    }
    function show() {
      var playing = !audio.paused && !audio.ended;
      btn.classList.toggle('is-playing', playing);
      label.textContent = playing ? 'Pause' : (audio.currentTime > 0 && !audio.ended ? 'Resume' : 'Listen');
      /* Restart only appears once there is something to go back from. */
      if (again) again.hidden = !(audio.currentTime > 0);
      if (meta) {
        meta.textContent = (audio.currentTime > 0 && !audio.ended && isFinite(audio.duration))
          ? clock(audio.currentTime) + ' / ' + clock(audio.duration)
          : meta.getAttribute('data-default');
      }
    }

    btn.addEventListener('click', function () {
      if (audio.paused) { audio.play().catch(function () { show(); }); }
      else { audio.pause(); }
    });
    if (again) {
      again.addEventListener('click', function () {
        audio.currentTime = 0;
        audio.play().catch(function () { show(); });
      });
    }
    ['play', 'pause', 'ended', 'timeupdate', 'loadedmetadata', 'seeked'].forEach(function (ev) {
      audio.addEventListener(ev, show);
    });
  });

  /* ---- Privacy-first analytics ----
     Lives here (not main.js) so every page that loads the shared nav is
     counted. Guarded so pages loading both site.js and main.js only fire once. */
  if (window.__loTracked) return;
  window.__loTracked = true;

  var visitorId = localStorage.getItem('lol_visitor_id');
  if (!visitorId) {
    visitorId = (window.crypto && crypto.randomUUID)
      ? crypto.randomUUID()
      : 'v-' + Math.random().toString(36).slice(2) + Date.now().toString(36);
    localStorage.setItem('lol_visitor_id', visitorId);
  }

  fetch('https://api.littleoatlearners.com/api/analytics/track', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ visitor_id: visitorId, page: window.location.pathname })
  }).catch(function () { /* analytics is best-effort — never block the page */ });
})();
