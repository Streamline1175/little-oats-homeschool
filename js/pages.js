/* The Home, OatSmart and Pricing pages: the app finder, the picture tour, the monthly/yearly switch and downloads. */
(function () {
  var all = function (q, from) { return Array.prototype.slice.call((from || document).querySelectorAll(q)); };
  var press = function (buttons, on) { buttons.forEach(function (b) { b.setAttribute('aria-pressed', String(b === on)); }); };

  /* ---- Home: "What do you need help with?" ---- */
  var needs = all('[data-need]');
  function show(need) {
    var button = needs.filter(function (b) { return b.dataset.need === need; })[0];
    if (!button) return false;
    press(needs, button);
    all('[data-kinds]').forEach(function (li) { li.hidden = need !== 'all' && li.dataset.kinds.split(' ').indexOf(need) < 0; });
    return true;
  }
  needs.forEach(function (b) { b.addEventListener('click', function () { show(b.dataset.need); }); });
  /* The footer links straight to one kind of app, such as index.html#records. */
  function fromAddress() {
    var name = location.hash.slice(1);
    if (needs.length && show(name)) document.getElementById('find').scrollIntoView();
    var asked = name && document.getElementById(name);
    if (asked && asked.tagName === 'DETAILS') { asked.open = true; asked.scrollIntoView(); }
  }
  addEventListener('hashchange', fromAddress);
  fromAddress();

  /* ---- OatSmart: what is inside ---- */
  var picture = document.getElementById('tour-picture');
  var rooms = all('[data-picture]');
  rooms.forEach(function (b) {
    b.addEventListener('click', function () { press(rooms, b); picture.src = b.dataset.picture; picture.alt = b.dataset.alt;
      if (picture.getBoundingClientRect().top < 0) picture.scrollIntoView({ block: 'start', behavior: 'smooth' });
    });
  });

  /* ---- Monthly or yearly ---- */
  var pays = all('[data-pay]');
  pays.forEach(function (b) {
    b.addEventListener('click', function () {
      press(pays, b);
      all('[data-month]').forEach(function (el) { el.textContent = el.dataset[b.dataset.pay]; });
    });
  });

  /* ---- Downloads: the visitor's own system gets the big button ---- */
  var links = all('[data-os]');
  if (!links.length) return;
  var system = ((navigator.userAgentData && navigator.userAgentData.platform) || navigator.platform || '').toLowerCase() + ' ' + navigator.userAgent.toLowerCase();
  var phone = /iphone|ipad|android/.test(system) || (/mac/.test(system) && navigator.maxTouchPoints > 1);
  var os = /win/.test(system) && !/darwin/.test(system) ? 'windows' : /mac/.test(system) ? 'mac' : /linux/.test(system) ? 'linux' : 'mac';
  links.forEach(function (a) {
    var mine = a.dataset.os === os && !phone;
    a.classList.toggle('lh-btn', mine);
    a.querySelector('span').textContent = (mine ? 'Download for ' : '') + a.dataset.name;
  });
  var note = document.getElementById('on-a-phone');
  if (note) note.hidden = !phone;

  /* Until this answers, or if it can't, the links go to the page with every download. */
  var file = {
    mac: function (n) { return /\.dmg$/.test(n); },
    windows: function (n) { return /setup.*\.exe$/.test(n); },
    linux: function (n) { return /\.appimage$/.test(n); }
  };
  fetch('https://api.github.com/repos/Streamline1175/homeschool-releases/releases/latest')
    .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(function (release) {
      links.forEach(function (a) {
        var found = release.assets.filter(function (f) { return file[a.dataset.os](f.name.toLowerCase()); })[0];
        if (found) a.href = found.browser_download_url;
      });
    })
    .catch(function () {});

  /* The app is for adults, so we ask at each download. Nothing is stored. */
  var ask = document.getElementById('ask-age');
  if (!ask || !ask.showModal) return;
  var wanted = null;
  links.forEach(function (a) { a.addEventListener('click', function (e) { e.preventDefault(); wanted = a.href; ask.showModal(); }); });
  ask.addEventListener('close', function () { if (ask.returnValue === 'yes' && wanted) location.href = wanted; wanted = null; ask.returnValue = ''; });
  ask.addEventListener('click', function (e) { if (e.target === ask) ask.close(); });
})();
