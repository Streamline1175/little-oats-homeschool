/* Little Oat LLC — the menu on every page
   plus privacy-first page-view tracking. */
(function () {
  var menu  = document.querySelector('.lh-menu');
  var nav   = document.getElementById('lh-nav');
  var apps  = document.querySelector('.lh-apps');
  var panel = document.getElementById('lh-panel');

  function set(button, box, open) {
    button.setAttribute('aria-expanded', String(open));
    box.classList.toggle('is-open', open);
  }
  function isOpen(button) { return button.getAttribute('aria-expanded') === 'true'; }

  if (menu && nav && apps && panel) {
    /* On a phone the apps are already listed when the menu opens. */
    menu.addEventListener('click', function () {
      var open = !isOpen(menu);
      set(menu, nav, open);
      set(apps, panel, open);
    });
    apps.addEventListener('click', function () { set(apps, panel, !isOpen(apps)); });
    document.addEventListener('click', function (e) {
      if (isOpen(apps) && !isOpen(menu) && !apps.contains(e.target) && !panel.contains(e.target)) set(apps, panel, false);
    });
    document.addEventListener('keydown', function (e) {
      if (e.key !== 'Escape' || !(isOpen(apps) || isOpen(menu))) return;
      var back = isOpen(menu) ? menu : apps;
      set(apps, panel, false);
      set(menu, nav, false);
      back.focus();
    });
    /* A link to a place on the same page closes the menu too. */
    nav.addEventListener('click', function (e) {
      if (e.target.closest('a')) { set(apps, panel, false); set(menu, nav, false); }
    });
  }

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
     Every page loads this file, so each visit is counted once. */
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
