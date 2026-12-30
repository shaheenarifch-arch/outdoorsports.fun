/* The gear floor: pick a trip, the matching gear is laid out; tick what you already own and it is cleared away.
   Ticks are remembered in this browser only. Help: https://developer.mozilla.org/en-US/docs/Web/API/Window/localStorage */
(function () {
  var data = document.getElementById('floor-data');
  if (!data) return;
  data = JSON.parse(data.textContent);
  var floor = document.querySelector('.floor'), gear = document.querySelector('.gear'), list = document.querySelector('.list ul');
  var title = document.getElementById('list-title'), count = document.getElementById('list-count'), all = document.getElementById('list-all');
  var KEY = 'osf-own', own = {};
  try { own = JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { /* storage blocked: ticks last for this visit */ }

  function tally() {
    var boxes = list.querySelectorAll('input'), left = 0;
    boxes.forEach(function (b, i) { gear.children[i].classList.toggle('off', b.checked); if (!b.checked) left++; });
    count.textContent = left ? left + ' of ' + boxes.length + ' still to sort. Tick what you own.' : 'You have everything. Go outside.';
  }
  function wire() {
    [].forEach.call(list.children, function (li, i) {
      var box = li.querySelector('input'), a = gear.children[i];
      box.checked = !!own[box.value];
      box.addEventListener('change', function () {
        if (box.checked) own[box.value] = 1; else delete own[box.value];
        try { localStorage.setItem(KEY, JSON.stringify(own)); } catch (e) { /* see above */ }
        tally();
      });
      li.addEventListener('mouseenter', function () { a.classList.add('on'); });
      li.addEventListener('mouseleave', function () { a.classList.remove('on'); });
    });
    tally();
  }
  function link(item, cls) {
    var a = document.createElement('a');
    a.href = item.href; a.target = '_blank'; a.rel = 'sponsored nofollow noopener';
    if (cls) a.className = cls;
    return a;
  }
  function lay(key) {
    var t = data[key];
    floor.style.backgroundImage = 'linear-gradient(' + t.tint + ',' + t.tint + '),url("' + t.ground + '")';
    gear.textContent = ''; list.textContent = '';
    t.items.forEach(function (it, i) {
      var a = link(it, it.soft ? 'soft' : ''), im = new Image();
      a.style.setProperty('--n', i);
      im.alt = it.name; im.referrerPolicy = 'no-referrer'; im.decoding = 'async'; im.src = it.src;
      a.appendChild(im); gear.appendChild(a);
      var li = document.createElement('li'), lab = document.createElement('label'), box = document.createElement('input'), s = document.createElement('span');
      box.type = 'checkbox'; box.value = it.id; s.textContent = it.name;
      lab.appendChild(box); lab.appendChild(s);
      var shop = link(it); shop.textContent = it.price || 'Shop'; shop.setAttribute('aria-label', 'Shop ' + it.name + (it.price ? ', ' + it.price : ''));
      li.appendChild(lab); li.appendChild(shop); list.appendChild(li);
    });
    gear.classList.remove('drop'); void gear.offsetWidth; gear.classList.add('drop');
    title.textContent = t.title; all.textContent = t.all; all.href = '#' + key;
    wire();
  }
  document.querySelectorAll('.trips button').forEach(function (b, _, bs) {
    b.addEventListener('click', function () {
      bs.forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); });
      lay(b.dataset.trip);
    });
  });
  wire();

  /* Links such as /#optics open the full list they sit in. */
  function reveal() {
    var el = location.hash.length > 1 && document.getElementById(decodeURIComponent(location.hash.slice(1)));
    var d = el && el.closest('details');
    if (d && !d.open) { d.open = true; el.scrollIntoView(); }
  }
  window.addEventListener('hashchange', reveal); reveal();
})();
