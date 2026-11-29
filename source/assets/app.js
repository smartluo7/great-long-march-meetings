/* 《伟大的长征》会议全录 — 交互 */
(function () {
  'use strict';

  /* 在任何交互改变 DOM 之前，保存一份原始文档，供“下载 HTML”使用 */
  var ORIGINAL_HTML = '<!DOCTYPE html>\n' + document.documentElement.outerHTML;

  var sidebar = document.getElementById('sidebar');
  var backdrop = document.getElementById('backdrop');
  var menuBtn = document.getElementById('menuBtn');
  var progress = document.getElementById('progressBar');
  var links = Array.prototype.slice.call(document.querySelectorAll('.nav-link[data-target]'));

  function closeMenu() {
    sidebar.classList.remove('open');
    backdrop.classList.remove('show');
    menuBtn.setAttribute('aria-expanded', 'false');
    document.body.style.overflow = '';
  }

  function openMenu() {
    sidebar.classList.add('open');
    backdrop.classList.add('show');
    menuBtn.setAttribute('aria-expanded', 'true');
    document.body.style.overflow = 'hidden';
  }

  if (menuBtn) {
    menuBtn.addEventListener('click', function () {
      if (sidebar.classList.contains('open')) { closeMenu(); } else { openMenu(); }
    });
  }
  if (backdrop) backdrop.addEventListener('click', closeMenu);

  Array.prototype.forEach.call(document.querySelectorAll('.nav-link'), function (a) {
    a.addEventListener('click', function () {
      if (window.matchMedia('(max-width: 960px)').matches) closeMenu();
    });
  });

  /* ---------- 台词：纪要 / 明细 双 Tab ---------- */
  Array.prototype.forEach.call(document.querySelectorAll('[data-transcript]'), function (box) {
    var tabs = Array.prototype.slice.call(box.querySelectorAll('.t-tab'));
    var panes = Array.prototype.slice.call(box.querySelectorAll('.t-pane'));

    function select(name, focus) {
      tabs.forEach(function (t) {
        var on = t.getAttribute('data-tab') === name;
        t.classList.toggle('is-active', on);
        t.setAttribute('aria-selected', on ? 'true' : 'false');
        t.tabIndex = on ? 0 : -1;
        if (on && focus) t.focus();
      });
      panes.forEach(function (p) {
        var on = p.getAttribute('data-pane') === name;
        p.hidden = !on;
        p.classList.toggle('is-active', on);
      });
    }

    tabs.forEach(function (t) {
      t.addEventListener('click', function () { select(t.getAttribute('data-tab'), false); });
    });

    box.addEventListener('keydown', function (e) {
      if (e.key !== 'ArrowLeft' && e.key !== 'ArrowRight') return;
      var i = tabs.indexOf(document.activeElement);
      if (i < 0) return;
      e.preventDefault();
      var next = e.key === 'ArrowRight' ? (i + 1) % tabs.length : (i - 1 + tabs.length) % tabs.length;
      select(tabs[next].getAttribute('data-tab'), true);
    });
  });

  /* ---------- 剧照灯箱 ---------- */
  var lb = document.getElementById('lightbox');
  var lbImg = document.getElementById('lbImg');
  var lbCap = document.getElementById('lbCap');
  var lbClose = document.getElementById('lbClose');
  var lastFocus = null;

  function captionFor(img) {
    var fig = img.closest ? img.closest('figure') : null;
    var cap = fig ? fig.querySelector('figcaption') : null;
    return cap ? cap.textContent.replace(/\s+/g, ' ').trim() : (img.alt || '');
  }

  function openLightbox(img) {
    if (!lb) return;
    lastFocus = document.activeElement;
    lbImg.src = img.currentSrc || img.src;
    lbImg.alt = img.alt || '';
    lbCap.textContent = captionFor(img);
    lb.hidden = false;
    document.body.classList.add('lb-open');
    if (lbClose) lbClose.focus();
  }

  function closeLightbox() {
    if (!lb || lb.hidden) return;
    lb.hidden = true;
    document.body.classList.remove('lb-open');
    lbImg.src = '';
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }

  Array.prototype.forEach.call(document.querySelectorAll('.still img, .poster img'), function (img) {
    img.setAttribute('tabindex', '0');
    img.setAttribute('role', 'button');
    img.setAttribute('aria-label', '放大查看：' + (img.alt || '剧照'));
    img.addEventListener('click', function () { openLightbox(img); });
    img.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        openLightbox(img);
      }
    });
  });

  if (lbClose) lbClose.addEventListener('click', closeLightbox);
  if (lb) {
    lb.addEventListener('click', function (e) {
      if (e.target === lb || e.target.classList.contains('lb-figure')) closeLightbox();
    });
  }

  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') {
      if (lb && !lb.hidden) { closeLightbox(); } else { closeMenu(); }
    }
  });

  /* ---------- 下载 ---------- */
  function b64ToBlob(b64, type) {
    var bin = window.atob(b64);
    var len = bin.length;
    var bytes = new Uint8Array(len);
    for (var i = 0; i < len; i++) bytes[i] = bin.charCodeAt(i);
    return new Blob([bytes], { type: type });
  }

  function saveBlob(blob, filename) {
    var url = URL.createObjectURL(blob);
    var a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    setTimeout(function () { URL.revokeObjectURL(url); }, 4000);
  }

  function downloadSelf() {
    saveBlob(new Blob([ORIGINAL_HTML], { type: 'text/html;charset=utf-8' }), '伟大的长征·会议全录.html');
  }

  function downloadTranscript() {
    var el = document.getElementById('transcriptB64');
    if (!el) return;
    var b64 = el.textContent.replace(/\s+/g, '');
    saveBlob(b64ToBlob(b64, 'text/html;charset=utf-8'), '伟大的长征·台词明细.html');
  }

  Array.prototype.forEach.call(document.querySelectorAll('[data-dl]'), function (btn) {
    btn.addEventListener('click', function () {
      if (btn.getAttribute('data-dl') === 'html') downloadSelf();
      else downloadTranscript();
    });
  });

  /* ---------- 进度条 ---------- */
  function onScroll() {
    var doc = document.documentElement;
    var max = doc.scrollHeight - window.innerHeight;
    var p = max > 0 ? window.scrollY / max : 0;
    if (progress) progress.style.transform = 'scaleX(' + Math.min(1, Math.max(0, p)) + ')';
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', onScroll);
  onScroll();

  /* ---------- 章节高亮 ---------- */
  if ('IntersectionObserver' in window && links.length) {
    var byId = {};
    links.forEach(function (l) { byId[l.getAttribute('data-target')] = l; });
    var targets = links.map(function (l) { return document.getElementById(l.getAttribute('data-target')); })
      .filter(Boolean);

    var visible = {};
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        visible[en.target.id] = en.isIntersecting ? en.intersectionRatio : 0;
      });
      var bestId = null, best = 0;
      Object.keys(visible).forEach(function (id) {
        if (visible[id] > best) { best = visible[id]; bestId = id; }
      });
      if (bestId && byId[bestId]) {
        links.forEach(function (l) { l.classList.remove('active'); });
        byId[bestId].classList.add('active');
      }
    }, { rootMargin: '-12% 0px -55% 0px', threshold: [0, .2, .5, 1] });
    targets.forEach(function (t) { io.observe(t); });
  }

  /* ---------- 滚动显现 ---------- */
  var reveals = Array.prototype.slice.call(document.querySelectorAll('.reveal'));
  if ('IntersectionObserver' in window && reveals.length &&
      !window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    var revealVisible = function () {
      var vh = window.innerHeight || document.documentElement.clientHeight;
      reveals.forEach(function (el) {
        if (el.classList.contains('in')) return;
        var r = el.getBoundingClientRect();
        if (r.top < vh * 1.2 && r.bottom > -vh * 0.2) el.classList.add('in');
      });
    };

    /* 先用 .js 开启隐藏态，再把首屏元素同步标记出来，避免无脚本时空白 */
    document.documentElement.classList.add('js');
    revealVisible();

    var rio = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) {
          en.target.classList.add('in');
          rio.unobserve(en.target);
        }
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    reveals.forEach(function (el) { rio.observe(el); });

    /* 快速滚动或 Safari 回调延迟时的兜底，保证内容不会长期停在透明态 */
    var revealTimer = null;
    var revealLater = function () {
      if (revealTimer) return;
      revealTimer = setTimeout(function () {
        revealTimer = null;
        revealVisible();
      }, 160);
    };
    window.addEventListener('scroll', revealLater, { passive: true });
    window.addEventListener('resize', revealLater);
    window.addEventListener('load', revealVisible);
    window.addEventListener('pageshow', revealVisible);
    document.addEventListener('visibilitychange', function () {
      if (!document.hidden) revealVisible();
    });
  }
})();
