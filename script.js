/* ============================================================
   ASTRA DIGITAL — interactions
   nav state · mobile sheet · staggered scroll reveal
   tabs · faq · modal · forms
   ============================================================ */
(function () {
  'use strict';

  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- 1. Nav: hairline appears once the page moves ---------- */
  var nav = document.getElementById('nav');
  var progress = document.getElementById('navProgress');
  var darkZones = document.querySelectorAll('[data-nav-dark]');

  if (nav) {
    var onScroll = function () {
      nav.classList.toggle('is-stuck', window.scrollY > 8);

      if (progress) {
        var max = document.documentElement.scrollHeight - window.innerHeight;
        progress.style.transform = 'scaleX(' + (max > 0 ? window.scrollY / max : 0) + ')';
      }

      // the header takes the dark theme while a dark band passes behind it
      // (+6 so it also reads the dark hero sitting right below the bar at the top)
      var edge = nav.getBoundingClientRect().bottom + 6;
      var overDark = false;
      Array.prototype.forEach.call(darkZones, function (zone) {
        var r = zone.getBoundingClientRect();
        if (r.top <= edge && r.bottom >= edge) overDark = true;
      });
      nav.classList.toggle('is-dark', overDark);
    };
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });
    window.addEventListener('resize', onScroll);
  }

  /* ---------- 2. Mobile sheet ---------- */
  var burger = document.getElementById('navBurger');
  var sheet = document.getElementById('navSheet');

  if (burger && sheet) {
    var setSheet = function (open) {
      if (open && nav) sheet.style.top = Math.round(nav.getBoundingClientRect().height) + 'px';
      burger.setAttribute('aria-expanded', String(open));
      burger.setAttribute('aria-label', open ? 'Закрити меню' : 'Відкрити меню');
      sheet.classList.toggle('is-open', open);
      document.body.style.overflow = open ? 'hidden' : '';
    };

    burger.addEventListener('click', function () {
      setSheet(burger.getAttribute('aria-expanded') !== 'true');
    });
    sheet.addEventListener('click', function (e) {
      if (e.target.closest('a, button')) setSheet(false);
    });
    window.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && sheet.classList.contains('is-open')) setSheet(false);
    });
  }

  /* ---------- 3. Scroll choreography ---------- */
  /* Split section headlines into words so they can set line by line. */
  function splitWords(el) {
    var frag = document.createDocumentFragment();
    var index = 0;

    var pushWords = function (text, target) {
      text.split(/(\s+)/).forEach(function (chunk) {
        if (!chunk) return;
        if (/^\s+$/.test(chunk)) { target.appendChild(document.createTextNode(' ')); return; }
        var word = document.createElement('span');
        word.className = 'w';
        var inner = document.createElement('i');
        inner.textContent = chunk;
        inner.style.setProperty('--i', index++);
        word.appendChild(inner);
        target.appendChild(word);
      });
    };

    Array.prototype.slice.call(el.childNodes).forEach(function (node) {
      if (node.nodeType === 3) {
        pushWords(node.textContent, frag);
      } else if (node.nodeType === 1) {
        // keep wrappers such as the grey second clause, split what's inside
        var clone = node.cloneNode(false);
        pushWords(node.textContent, clone);
        frag.appendChild(clone);
      }
    });

    el.textContent = '';
    el.appendChild(frag);
    el.setAttribute('data-split', '');
  }

  if (!reduceMotion) {
    document.querySelectorAll('.head h2, .page-head h1').forEach(splitWords);
  }

  /* Number the children of any group so CSS can cascade their delays. */
  function indexChildren(selector, childSelector) {
    document.querySelectorAll(selector).forEach(function (group) {
      Array.prototype.slice.call(group.querySelectorAll(childSelector)).forEach(function (child, i) {
        child.style.setProperty('--i', i);
      });
    });
  }

  indexChildren('.cells', '.cell');
  indexChildren('.strip', '.strip__cell');
  indexChildren('.faq', '.faq__item');
  indexChildren('.flow', '.flow__item');
  indexChildren('.mission__grid', '.mission__pillar');
  document.querySelectorAll('.cells .cell').forEach(function (cell) {
    var i = cell.style.getPropertyValue('--i');
    Array.prototype.slice.call(cell.children).forEach(function (child) {
      child.style.setProperty('--i', i);
    });
  });

  /* One observer drives every entrance. */
  var watched = document.querySelectorAll('[data-reveal], [data-split], .cells, .strip, .faq, .flow, .mission__grid');

  if (reduceMotion || !('IntersectionObserver' in window)) {
    watched.forEach(function (el) { el.classList.add('is-in'); });
  } else {
    var observer = new IntersectionObserver(function (entries, obs) {
      entries.filter(function (e) { return e.isIntersecting; })
        .forEach(function (entry, i) {
          var el = entry.target;
          // siblings that appear together cascade rather than land as one block
          if (el.hasAttribute('data-reveal') && !el.style.getPropertyValue('--i')) {
            el.style.setProperty('--i', Math.min(i, 5));
          }
          el.classList.add('is-in');
          obs.unobserve(el);
        });
    }, { threshold: 0.12, rootMargin: '0px 0px -8% 0px' });

    watched.forEach(function (el) { observer.observe(el); });
  }

  /* ---------- 3b. Mobile action bar ---------- */
  var bar = document.getElementById('actionBar');
  if (bar) {
    var closing = document.querySelector('.final');
    var update = function () {
      var past = window.scrollY > window.innerHeight * 0.7;
      // stand down where the page makes the same offer full size
      var atClosing = closing && closing.getBoundingClientRect().top < window.innerHeight;
      bar.classList.toggle('is-in', past && !atClosing);
    };
    update();
    window.addEventListener('scroll', update, { passive: true });
    window.addEventListener('resize', update);
  }

  /* ---------- 4. FAQ disclosures ---------- */
  document.querySelectorAll('.faq__q').forEach(function (btn) {
    var item = btn.closest('.faq__item');
    btn.addEventListener('click', function () {
      var open = btn.getAttribute('aria-expanded') === 'true';
      btn.setAttribute('aria-expanded', String(!open));
      item.classList.toggle('is-open', !open);
    });
  });

  /* ---------- 5. Service rail (vertical tabs) ---------- */
  var railList = document.querySelector('.vtabs__rail[role="tablist"]');

  if (railList) {
    var tabs = Array.prototype.slice.call(railList.querySelectorAll('[role="tab"]'));

    var selectTab = function (tab, focus) {
      tabs.forEach(function (t) {
        var on = t === tab;
        t.setAttribute('aria-selected', String(on));
        t.tabIndex = on ? 0 : -1;
        var panel = document.getElementById(t.getAttribute('aria-controls'));
        if (panel) panel.hidden = !on;
      });
      if (focus) tab.focus();
    };

    tabs.forEach(function (tab) {
      tab.addEventListener('click', function () { selectTab(tab, false); });
    });

    railList.addEventListener('keydown', function (e) {
      var i = tabs.indexOf(document.activeElement);
      if (i === -1) return;
      // The rail is vertical on desktop and horizontal once it collapses,
      // so both axes move between tabs.
      var next = null;
      if (e.key === 'ArrowDown' || e.key === 'ArrowRight') next = (i + 1) % tabs.length;
      else if (e.key === 'ArrowUp' || e.key === 'ArrowLeft') next = (i - 1 + tabs.length) % tabs.length;
      else if (e.key === 'Home') next = 0;
      else if (e.key === 'End') next = tabs.length - 1;
      if (next === null) return;
      e.preventDefault();
      selectTab(tabs[next], true);
    });

    /* #panel-ads in the URL opens that service and scrolls the section into view. */
    var hash = window.location.hash;
    if (hash.indexOf('#panel-') === 0) {
      var wanted = tabs.filter(function (t) { return '#' + t.getAttribute('aria-controls') === hash; })[0];
      if (wanted) {
        selectTab(wanted, false);
        var section = document.getElementById('services');
        if (section) section.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }
    }

    /* Anchor links in the service nav (.svc-anchor) open the matching tab. */
    document.addEventListener('click', function (e) {
      var anchor = e.target.closest('.svc-anchor');
      if (!anchor) return;
      var href = anchor.getAttribute('href');
      if (!href || href.indexOf('#panel-') !== 0) return;
      e.preventDefault();
      var panelId = href.slice(1);
      var target = tabs.filter(function (t) { return t.getAttribute('aria-controls') === panelId; })[0];
      if (target) {
        selectTab(target, false);
        var section = document.getElementById('services');
        if (section) {
          section.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }
        /* Update anchors active state */
        document.querySelectorAll('.svc-anchor').forEach(function (a) {
          a.classList.toggle('is-active', a.getAttribute('href') === href);
        });
        history.pushState(null, '', href);
      }
    });
  }

  /* ---------- 6. Modal ---------- */
  var modal = document.getElementById('contactModal');

  if (modal) {
    var dialog = modal.querySelector('.modal__dialog');
    var topicSelect = document.getElementById('fTopic');
    var lastFocused = null;

    var focusables = function () {
      return Array.prototype.filter.call(
        dialog.querySelectorAll('a[href], button, input, select, textarea, [tabindex]:not([tabindex="-1"])'),
        function (el) { return !el.disabled && el.offsetParent !== null; }
      );
    };

    var openModal = function (trigger) {
      lastFocused = trigger || document.activeElement;
      modal.hidden = false;
      document.body.style.overflow = 'hidden';

      var topic = trigger && trigger.getAttribute('data-modal-topic');
      if (topic && topicSelect) {
        Array.prototype.forEach.call(topicSelect.options, function (opt) {
          if (opt.text === topic) topicSelect.value = opt.value;
        });
      }

      var first = focusables()[0];
      if (first) first.focus();
    };

    var closeModal = function () {
      modal.hidden = true;
      document.body.style.overflow = '';
      if (lastFocused) lastFocused.focus();
    };

    document.querySelectorAll('[data-modal-open]').forEach(function (btn) {
      btn.addEventListener('click', function () { openModal(btn); });
    });
    modal.querySelectorAll('[data-modal-close]').forEach(function (btn) {
      btn.addEventListener('click', closeModal);
    });

    document.addEventListener('keydown', function (e) {
      if (modal.hidden) return;
      if (e.key === 'Escape') { closeModal(); return; }
      if (e.key !== 'Tab') return;

      var items = focusables();
      if (!items.length) return;
      var first = items[0];
      var last = items[items.length - 1];

      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    });

  }

  /* ---------- 7. Forms ---------- */
  /* Leads go through the SkyBreeze relay Worker: the Telegram bot token lives in
     the Worker's secrets, never on the site. Source: worker/telegram-proxy.js. */
  var RU = document.documentElement.lang === 'ru';
  var T = RU
    ? { sending: 'Отправляем заявку…', failed: 'Не удалось отправить. Напишите или позвоните нам:' }
    : { sending: 'Надсилаємо заявку…', failed: 'Не вдалося надіслати. Напишіть або зателефонуйте нам:' };
  var LEAD_ENDPOINT = 'https://skybreeze-lead.skybreeze-agency.workers.dev';

  /* Resolves only when the relay confirms delivery. Telegram's Markdown breaks on a
     lone "_" or "*", so a contact such as @my_shop is escaped before sending. */
  function sendToTelegram(contact, topic, page) {
    var ctrl = 'AbortController' in window ? new AbortController() : null;
    var timer = ctrl && setTimeout(function () { ctrl.abort(); }, 15000);
    return fetch(LEAD_ENDPOINT, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      signal: ctrl ? ctrl.signal : undefined,
      body: JSON.stringify({ contact: contact.replace(/([_*`\[])/g, '\\$1'), topic: topic, page: page })
    }).then(function (r) { return r.json(); }).then(function (d) {
      if (!d || !d.ok) throw new Error('not delivered');
    }).finally(function () { clearTimeout(timer); });
  }

  function bindForm(form, status) {
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      if (form.hasAttribute('data-busy')) return;
      if (!form.checkValidity()) { form.reportValidity(); return; }
      form.setAttribute('data-busy', '');
      var btn = form.querySelector('[type="submit"]');
      if (btn) btn.disabled = true;
      if (status) status.textContent = T.sending;
      var contact = (form.querySelector('[name="contact"]') || {}).value || '—';
      var topic   = (form.querySelector('[name="topic"]')   || {}).value || '—';
      var page    = (RU ? 'ru/' : '') + (window.location.pathname.split('/').pop() || 'index.html');
      sendToTelegram(contact, topic, page).then(function () {
        try { sessionStorage.setItem('skybreeze:lead', String(Date.now())); } catch (err) { /* private mode */ }
        window.location.href = 'thanks.html';
      }).catch(function () {
        form.removeAttribute('data-busy');
        if (btn) btn.disabled = false;
        if (status) status.innerHTML = T.failed + ' <a href="https://t.me/SkyBreezePR" target="_blank" rel="noopener">Telegram</a>, <a href="tel:+380689239682">+380 68 923 96 82</a>.';
      });
    });
  }

  document.querySelectorAll('form[data-lead]').forEach(function (f) { bindForm(f, f.querySelector('.form__status')); });

  /* ---------- 7a. Price calculator ---------- */
  document.querySelectorAll('[data-calc]').forEach(function (calc) {
    var total = calc.querySelector('[data-total]'), term = calc.querySelector('[data-term]:not(input)');
    var fmt = function (n) { return String(n).replace(/\B(?=(\d{3})+$)/g, '\u00a0'); };
    var recount = function () {
      var base = calc.querySelector('[name="calc-base"]:checked'), sum = { uah: 0, usd: 0 };
      var picked = [base].concat(Array.prototype.slice.call(calc.querySelectorAll('[type="checkbox"]:checked')));
      picked.forEach(function (i) { sum[i.getAttribute('data-cur')] += +i.getAttribute('data-price'); });
      var text = (base.hasAttribute('data-from') ? calc.getAttribute('data-word-from') + ' ' : '') + fmt(sum.uah) + '\u00a0₴' + (sum.usd ? ' + $' + sum.usd : '');
      total.textContent = text;
      term.textContent = base.getAttribute('data-term');
      calc.querySelector('[name="topic"]').value = picked.map(function (i) { return i.value; }).join(' + ') + ' = ' + text;
    };
    calc.addEventListener('change', recount);
    recount();
  });

  /* Calls and Telegram taps are leads too: visible to GTM as a "contact_click" event. */
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href^="tel:"], a[href*="t.me/"], a[href^="mailto:"]');
    if (!a) return;
    var h = a.getAttribute('href');
    (window.dataLayer = window.dataLayer || []).push({ event: 'contact_click',
      contact_method: h.indexOf('tel:') === 0 ? 'phone' : h.indexOf('mailto:') === 0 ? 'email' : 'telegram' });
  });

  /* ---------- 7b. Frozen video frame ---------- */
  /* The "before" side is the same clip held on one frame, so the comparison
     is the same asset rather than two different pieces of footage. */
  document.querySelectorAll('video[data-freeze]').forEach(function (v) {
    var at = parseFloat(v.getAttribute('data-freeze')) || 0.5;
    var hold = function () {
      try { v.currentTime = Math.min(at, (v.duration || at) - 0.05); } catch (e) { /* not seekable yet */ }
      v.pause();
    };
    v.addEventListener('loadeddata', hold, { once: true });
    v.addEventListener('seeked', function () { v.pause(); });
    if (v.readyState >= 2) hold();
  });

  /* Clips load only when the reader gets near them, not on page open. */
  var clips = document.querySelectorAll('video[data-freeze], video[data-autoplay]');
  var wake = function (v) {
    v.preload = 'auto';
    if (v.hasAttribute('data-autoplay')) { var p = v.play(); if (p && p.catch) p.catch(function () {}); }
    else v.load();
  };
  if ('IntersectionObserver' in window) {
    var clipObserver = new IntersectionObserver(function (entries, obs) {
      entries.forEach(function (e) { if (e.isIntersecting) { obs.unobserve(e.target); wake(e.target); } });
    }, { rootMargin: '300px' });
    clips.forEach(function (v) { clipObserver.observe(v); });
  } else clips.forEach(wake);

  /* ---------- 8. Motion demo toggle ---------- */
  var demo = document.getElementById('motionDemo');
  if (demo) {
    demo.querySelectorAll('[data-motion]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        var on = btn.getAttribute('data-motion') === 'on';
        demo.classList.toggle('is-motion', on);
        demo.querySelectorAll('[data-motion]').forEach(function (b) {
          var active = b === btn;
          b.classList.toggle('is-on', active);
          b.setAttribute('aria-pressed', String(active));
        });
      });
    });
  }
})();
