/* Ragavendra interactive enhancements — zero dependencies, works on file:// and http:// */
(() => {
  'use strict';

  const rootEl = document.documentElement;
  const ROOT = rootEl.dataset.root || '';
  const $ = (sel, ctx = document) => ctx.querySelector(sel);
  const $$ = (sel, ctx = document) => Array.from(ctx.querySelectorAll(sel));

  const STORE = {
    theme: 'af_theme',
    saved: 'af_shortlist_v1',
    compare: 'af_compare_v1',
  };

  function readJSON(key, fallback) {
    try {
      const raw = localStorage.getItem(key);
      return raw ? JSON.parse(raw) : fallback;
    } catch {
      return fallback;
    }
  }

  function writeJSON(key, value) {
    try {
      localStorage.setItem(key, JSON.stringify(value));
    } catch {
      /* ignore storage quota errors */
    }
  }

  function inr(n, sym = true) {
    const val = Math.round(Number(n) || 0);
    const sign = val < 0 ? '-' : '';
    const s = String(Math.abs(val));
    let formatted = s;
    if (s.length > 3) {
      const last = s.slice(-3);
      let rest = s.slice(0, -3);
      const parts = [];
      while (rest.length > 2) {
        parts.unshift(rest.slice(-2));
        rest = rest.slice(0, -2);
      }
      if (rest) parts.unshift(rest);
      formatted = parts.join(',') + ',' + last;
    }
    return sign + (sym ? '₹' : '') + formatted;
  }

  function calcEmi(price, rate = 9.5, months = 60, downRatio = 0.2) {
    const principal = Math.max(0, price * (1 - downRatio));
    const r = rate / 1200;
    if (r === 0) return principal / months;
    const factor = Math.pow(1 + r, months);
    return (principal * r * factor) / (factor - 1);
  }

  function esc(str) {
    return String(str ?? '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function pageData(id) {
    const el = document.getElementById(id);
    if (!el) return null;
    try {
      return JSON.parse(el.textContent);
    } catch {
      return null;
    }
  }

  /* ------------------------------------------------------------ Toast */
  let toastTimer = null;
  function showToast(msg) {
    let el = document.getElementById('af-toast');
    if (!el) {
      el = document.createElement('div');
      el.id = 'af-toast';
      el.className = 'toast';
      el.setAttribute('role', 'status');
      el.setAttribute('aria-live', 'polite');
      document.body.appendChild(el);
    }
    el.textContent = msg;
    el.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.remove('show'), 2600);
  }

  /* ------------------------------------------------------------ Theme */
  function initTheme() {
    const btn = $('#theme-btn');
    if (!btn) return;
    const modes = ['auto', 'light', 'dark'];
    const labels = {
      auto: 'Theme: Auto (system)',
      light: 'Theme: Light mode',
      dark: 'Theme: Dark mode',
    };
    const icons = {
      auto: '<svg viewBox="0 0 20 20" width="18" height="18" aria-hidden="true"><circle cx="10" cy="10" r="7" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M10 3a7 7 0 0 0 0 14z" fill="currentColor"/></svg>',
      light: '<svg viewBox="0 0 20 20" width="18" height="18" aria-hidden="true"><circle cx="10" cy="10" r="4" fill="currentColor"/><path d="M10 2v2M10 16v2M2 10h2M16 10h2M4.3 4.3l1.4 1.4M14.3 14.3l1.4 1.4M15.7 4.3l-1.4 1.4M5.7 14.3l-1.4 1.4" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>',
      dark: '<svg viewBox="0 0 20 20" width="18" height="18" aria-hidden="true"><path d="M15.5 12.7A6.5 6.5 0 0 1 7.3 4.5a6.5 6.5 0 1 0 8.2 8.2z" fill="currentColor"/></svg>',
    };

    function apply(mode, announce = false) {
      if (mode === 'auto') {
        rootEl.removeAttribute('data-theme');
        try { localStorage.removeItem(STORE.theme); } catch {}
      } else {
        rootEl.setAttribute('data-theme', mode);
        try { localStorage.setItem(STORE.theme, mode); } catch {}
      }
      btn.dataset.mode = mode;
      btn.setAttribute('aria-label', labels[mode]);
      btn.setAttribute('title', labels[mode]);
      btn.innerHTML = `${icons[mode]}<span class="theme-txt">${mode === 'auto' ? 'Auto' : mode === 'light' ? 'Light' : 'Dark'}</span>`;
      if (announce) showToast(labels[mode]);
    }

    const saved = (() => {
      try { return localStorage.getItem(STORE.theme) || 'auto'; } catch { return 'auto'; }
    })();
    apply(modes.includes(saved) ? saved : 'auto', false);

    btn.addEventListener('click', () => {
      const current = btn.dataset.mode || 'auto';
      const next = modes[(modes.indexOf(current) + 1) % modes.length];
      apply(next, true);
    });
  }

  /* ------------------------------------------------------------ Shortlist (Saved Cars & Vendors) */
  function getSaved() {
    const data = readJSON(STORE.saved, { cars: [], vendors: [] });
    return {
      cars: Array.isArray(data.cars) ? data.cars : [],
      vendors: Array.isArray(data.vendors) ? data.vendors : [],
    };
  }

  function setSaved(data) {
    writeJSON(STORE.saved, data);
    syncSavedUI();
  }

  function toggleSavedItem(kind, item) {
    const saved = getSaved();
    const list = kind === 'car' ? saved.cars : saved.vendors;
    const idx = list.findIndex((x) => x.slug === item.slug);
    if (idx >= 0) {
      list.splice(idx, 1);
      setSaved(saved);
      showToast(`Removed ${item.title} from shortlist`);
      return false;
    }
    list.push(item);
    setSaved(saved);
    showToast(`Saved ${item.title} to shortlist`);
    return true;
  }

  function isSaved(kind, slug) {
    const saved = getSaved();
    const list = kind === 'car' ? saved.cars : saved.vendors;
    return list.some((x) => x.slug === slug);
  }

  function syncSavedUI() {
    const saved = getSaved();
    const total = saved.cars.length + saved.vendors.length;
    const badge = $('#shortlist-count');
    if (badge) {
      badge.textContent = total;
      badge.hidden = total === 0;
    }
    $$('[data-save-kind][data-save-slug]').forEach((btn) => {
      const active = isSaved(btn.dataset.saveKind, btn.dataset.saveSlug);
      btn.setAttribute('aria-pressed', active ? 'true' : 'false');
      btn.classList.toggle('is-saved', active);
      const labelEl = btn.querySelector('.save-label');
      if (labelEl) labelEl.textContent = active ? 'Saved' : 'Save';
    });
    renderShortlistDrawer();
  }

  function renderShortlistDrawer() {
    const body = $('#shortlist-body');
    const foot = $('#shortlist-foot');
    if (!body || !foot) return;
    const saved = getSaved();
    const total = saved.cars.length + saved.vendors.length;
    if (total === 0) {
      body.innerHTML = `
        <div class="empty-drawer">
          <p><strong>Your shortlist is empty</strong></p>
          <p class="small">Tap the heart on any used car or event vendor to save it here while you compare options.</p>
          <div class="hero-cta" style="margin-top:12px">
            <a class="btn sm" href="${ROOT}cars.html">Browse cars</a>
            <a class="btn sm ghost" href="${ROOT}events.html">Explore vendors</a>
          </div>
        </div>`;
      foot.innerHTML = '';
      return;
    }

    let html = '';
    if (saved.cars.length) {
      html += `<div class="drawer-group"><h4>Saved cars (${saved.cars.length})</h4><ul class="drawer-list">`;
      for (const c of saved.cars) {
        html += `<li class="drawer-item">
          <span class="swatch-dot" style="background:${esc(c.colour || '#e0432a')}"></span>
          <div class="drawer-meta">
            <a href="${ROOT}${esc(c.href)}">${esc(c.title)}</a>
            <span>${esc(c.sub || '')} · <strong>${esc(c.price || '')}</strong></span>
          </div>
          <button type="button" class="icon-btn" data-remove-saved="car" data-slug="${esc(c.slug)}" aria-label="Remove ${esc(c.title)}">&times;</button>
        </li>`;
      }
      html += `</ul></div>`;
    }
    if (saved.vendors.length) {
      html += `<div class="drawer-group"><h4>Saved event vendors (${saved.vendors.length})</h4><ul class="drawer-list">`;
      for (const v of saved.vendors) {
        html += `<li class="drawer-item">
          <span class="swatch-dot" style="background:${esc(v.colour || '#f2a93b')}"></span>
          <div class="drawer-meta">
            <a href="${ROOT}${esc(v.href)}">${esc(v.title)}</a>
            <span>${esc(v.sub || '')} · <strong>${esc(v.price || '')}</strong></span>
          </div>
          <button type="button" class="icon-btn" data-remove-saved="vendor" data-slug="${esc(v.slug)}" aria-label="Remove ${esc(v.title)}">&times;</button>
        </li>`;
      }
      html += `</ul></div>`;
    }
    body.innerHTML = html;

    let footHtml = '<div class="drawer-actions">';
    if (saved.cars.length >= 2) {
      const slugs = saved.cars.slice(0, 3).map((x) => encodeURIComponent(x.slug)).join(',');
      footHtml += `<a class="btn sm block" href="${ROOT}cars.html?compare=${slugs}">Compare ${Math.min(3, saved.cars.length)} saved cars</a>`;
    }
    if (saved.vendors.length >= 1) {
      const cats = Array.from(new Set(saved.vendors.map((x) => x.catName).filter(Boolean)));
      const names = saved.vendors.map((x) => x.title).join(', ');
      const q = new URLSearchParams();
      if (cats.length) q.set('svcs', cats.join(','));
      if (names) q.set('vendors', names);
      footHtml += `<a class="btn gold sm block" href="${ROOT}events.html?${q.toString()}#plan">Enquire for saved vendors</a>`;
    }
    footHtml += `<button type="button" class="btn ghost sm block" id="clear-shortlist">Clear shortlist</button></div>`;
    foot.innerHTML = footHtml;
  }

  function initShortlist() {
    const openBtn = $('#shortlist-btn');
    const drawer = $('#shortlist-drawer');
    const backdrop = $('#drawer-backdrop');
    const closeBtn = $('#shortlist-close');

    function openDrawer() {
      if (!drawer) return;
      renderShortlistDrawer();
      drawer.hidden = false;
      if (backdrop) backdrop.hidden = false;
      requestAnimationFrame(() => drawer.classList.add('open'));
      document.body.classList.add('modal-open');
      if (closeBtn) closeBtn.focus();
    }

    function closeDrawer() {
      if (!drawer) return;
      drawer.classList.remove('open');
      document.body.classList.remove('modal-open');
      setTimeout(() => {
        if (!drawer.classList.contains('open')) {
          drawer.hidden = true;
          if (backdrop) backdrop.hidden = true;
        }
      }, 200);
      if (openBtn) openBtn.focus();
    }

    if (openBtn) openBtn.addEventListener('click', openDrawer);
    if (closeBtn) closeBtn.addEventListener('click', closeDrawer);
    if (backdrop) backdrop.addEventListener('click', closeDrawer);

    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') {
        if (drawer && !drawer.hidden) closeDrawer();
        const cmpModal = $('#compare-modal');
        if (cmpModal && !cmpModal.hidden) closeCompareModal();
      }
    });

    document.addEventListener('click', (e) => {
      const saveBtn = e.target.closest('[data-save-kind][data-save-slug]');
      if (saveBtn) {
        e.preventDefault();
        e.stopPropagation();
        toggleSavedItem(saveBtn.dataset.saveKind, {
          slug: saveBtn.dataset.saveSlug,
          title: saveBtn.dataset.saveTitle,
          sub: saveBtn.dataset.saveSub,
          price: saveBtn.dataset.savePrice,
          href: saveBtn.dataset.saveHref,
          colour: saveBtn.dataset.saveColour,
          catName: saveBtn.dataset.saveCat || '',
        });
        return;
      }

      const remBtn = e.target.closest('[data-remove-saved]');
      if (remBtn) {
        const kind = remBtn.dataset.removeSaved;
        const slug = remBtn.dataset.slug;
        const saved = getSaved();
        if (kind === 'car') saved.cars = saved.cars.filter((x) => x.slug !== slug);
        else saved.vendors = saved.vendors.filter((x) => x.slug !== slug);
        setSaved(saved);
        showToast('Removed from shortlist');
        return;
      }

      if (e.target.closest('#clear-shortlist')) {
        setSaved({ cars: [], vendors: [] });
        showToast('Shortlist cleared');
      }
    });

    syncSavedUI();
  }

  /* ------------------------------------------------------------ Share Buttons */
  function initShareButtons() {
    document.addEventListener('click', async (e) => {
      const btn = e.target.closest('[data-share-title]');
      if (!btn) return;
      const url = window.location.href;
      const title = btn.dataset.shareTitle || document.title;
      if (navigator.share) {
        try {
          await navigator.share({ title, url });
          return;
        } catch {
          /* fall back to clipboard */
        }
      }
      try {
        await navigator.clipboard.writeText(url);
        showToast('Link copied to clipboard');
      } catch {
        showToast('Copy the page address from your browser bar');
      }
    });
  }

  /* ------------------------------------------------------------ Back to Top */
  function initBackToTop() {
    const btn = $('#back-top');
    if (!btn) return;
    const onScroll = () => {
      btn.classList.toggle('show', window.scrollY > 420);
    };
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
    btn.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));
  }

  /* ------------------------------------------------------------ Enhanced Demo Forms */
  function initForms() {
    $$('form[data-ok]').forEach((form) => {
      // Set default min date to today for date inputs
      const dateIn = form.querySelector('input[type=date]');
      if (dateIn && !dateIn.min) {
        const now = new Date();
        const yyyy = now.getFullYear();
        const mm = String(now.getMonth() + 1).padStart(2, '0');
        const dd = String(now.getDate()).padStart(2, '0');
        dateIn.min = `${yyyy}-${mm}-${dd}`;
      }

      form.addEventListener('submit', (e) => {
        e.preventDefault();
        const fd = new FormData(form);
        const name = (fd.get('name') || '').toString().trim();
        const ref = 'AF-' + Math.floor(100000 + Math.random() * 900000);
        const lines = [];
        for (const [k, v] of fd.entries()) {
          const val = String(v).trim();
          if (!val || k === 'name') continue;
          const label = k.replace(/_/g, ' ').replace(/^\w/, (c) => c.toUpperCase());
          lines.push(`<li><b>${esc(label)}:</b> ${esc(val)}</li>`);
        }

        const ok = form.querySelector('.ok');
        ok.innerHTML = `
          <div class="ok-head">
            <strong>${name ? `Thanks, ${esc(name)}!` : 'Thanks!'} Reference ${ref}</strong>
            <span class="ok-badge">Demo preview</span>
          </div>
          <p>${esc(form.dataset.ok)}</p>
          ${lines.length ? `<ul class="ok-summary">${lines.slice(0, 6).join('')}</ul>` : ''}
          <button type="button" class="btn ghost sm ok-reset" style="margin-top:10px">Edit or send another</button>`;

        form.classList.add('sent');
        ok.setAttribute('tabindex', '-1');
        ok.focus();

        const resetBtn = ok.querySelector('.ok-reset');
        if (resetBtn) {
          resetBtn.addEventListener('click', () => {
            form.classList.remove('sent');
            const first = form.querySelector('input, select, textarea');
            if (first) first.focus();
          });
        }
      });
    });
  }

  /* ------------------------------------------------------------ Car Comparison (Cars Page + Detail Page) */
  function getCompareList() {
    const arr = readJSON(STORE.compare, []);
    return Array.isArray(arr) ? arr.slice(0, 3) : [];
  }

  function setCompareList(arr) {
    writeJSON(STORE.compare, arr.slice(0, 3));
    syncCompareUI();
  }

  function closeCompareModal() {
    const modal = $('#compare-modal');
    if (!modal) return;
    modal.hidden = true;
    document.body.classList.remove('modal-open');
  }

  function openCompareModal(explicitSlugs) {
    const cars = pageData('af-cars-data') || [];
    if (!cars.length) return;
    const slugs = explicitSlugs && explicitSlugs.length ? explicitSlugs : getCompareList();
    const selected = slugs.map((s) => cars.find((c) => c.slug === s)).filter(Boolean).slice(0, 3);
    if (selected.length < 2) {
      showToast('Select at least 2 cars to compare');
      return;
    }

    const modal = $('#compare-modal');
    const body = $('#compare-body');
    if (!modal || !body) return;

    const minPrice = Math.min(...selected.map((c) => c.price));
    const minKm = Math.min(...selected.map((c) => c.km));
    const maxScore = Math.max(...selected.map((c) => c.score));

    const rows = [
      ['Price', (c) => `<strong>${inr(c.price)}</strong>${c.price === minPrice ? ' <span class="cmp-best">Lowest</span>' : ''}`],
      ['Est. EMI (20% down, 5 yr)', (c) => `${inr(calcEmi(c.price))}/mo`],
      ['Status', (c) => `<span class="tag ${esc(c.status)}">${esc(c.statusLabel)}</span>`],
      ['Inspection score', (c) => `<strong>${c.score}/10</strong>${c.score === maxScore ? ' <span class="cmp-best">Top rated</span>' : ''}`],
      ['Year', (c) => esc(c.year)],
      ['Kilometres', (c) => `${inr(c.km, false)} km${c.km === minKm ? ' <span class="cmp-best">Lowest</span>' : ''}`],
      ['Fuel & gearbox', (c) => `${esc(c.fuel)} · ${esc(c.gear)}`],
      ['Ownership & city', (c) => `${esc(c.owner)} owner · ${esc(c.city)}`],
      ['Engine', (c) => esc(c.engine)],
      ['Power & torque', (c) => `${esc(c.power)}<br><span class="small">${esc(c.torque)}</span>`],
      ['Mileage', (c) => esc(c.mileage)],
      ['Seats & boot', (c) => `${esc(c.seats)} seats · ${esc(c.boot)}`],
      ['Key highlights', (c) => `<ul class="cmp-list">${(c.feats || []).slice(0, 4).map((f) => `<li>${esc(f)}</li>`).join('')}</ul>`],
    ];

    const colHeads = selected.map((c) => `
      <th>
        <div class="cmp-head">
          <span class="swatch-dot" style="background:${esc(c.colour)}"></span>
          <div>
            <a href="${ROOT}cars/${esc(c.slug)}.html">${esc(c.title)}</a>
            <div class="small">${esc(c.variant)}</div>
          </div>
          <button type="button" class="icon-btn" data-cmp-remove="${esc(c.slug)}" aria-label="Remove ${esc(c.title)}">&times;</button>
        </div>
      </th>`).join('');

    const tbody = rows.map(([label, fn]) =>
      `<tr><th scope="row">${esc(label)}</th>${selected.map((c) => `<td>${fn(c)}</td>`).join('')}</tr>`
    ).join('');

    body.innerHTML = `<div class="scroll"><table class="cmp-table"><thead><tr><th>Specification</th>${colHeads}</tr></thead><tbody>${tbody}</tbody></table></div>`;
    modal.hidden = false;
    document.body.classList.add('modal-open');
    const closeBtn = $('#compare-close');
    if (closeBtn) closeBtn.focus();
  }

  function syncCompareUI() {
    const list = getCompareList();
    $$('[data-cmp-slug]').forEach((btn) => {
      const active = list.includes(btn.dataset.cmpSlug);
      btn.setAttribute('aria-pressed', active ? 'true' : 'false');
      btn.classList.toggle('is-active', active);
      const lbl = btn.querySelector('.cmp-label');
      if (lbl) lbl.textContent = active ? 'Comparing' : 'Compare';
    });

    const tray = $('#compare-tray');
    if (!tray) return;
    const cars = pageData('af-cars-data') || [];
    const items = list.map((s) => cars.find((c) => c.slug === s)).filter(Boolean);
    if (!items.length) {
      tray.hidden = true;
      return;
    }
    tray.hidden = false;
    const chips = items.map((c) => `
      <span class="tray-chip">
        <span class="swatch-dot" style="background:${esc(c.colour)}"></span>
        <span>${esc(c.year)} ${esc(c.model)}</span>
        <button type="button" data-cmp-remove="${esc(c.slug)}" aria-label="Remove ${esc(c.title)}">&times;</button>
      </span>`).join('');
    $('#compare-tray-items').innerHTML = chips;
    const goBtn = $('#compare-go');
    if (goBtn) {
      goBtn.disabled = items.length < 2;
      goBtn.textContent = items.length < 2 ? 'Select 1 more car' : `Compare ${items.length} cars`;
    }
  }

  function initCompare() {
    document.addEventListener('click', (e) => {
      const btn = e.target.closest('[data-cmp-slug]');
      if (btn) {
        e.preventDefault();
        e.stopPropagation();
        const slug = btn.dataset.cmpSlug;
        const list = getCompareList();
        if (list.includes(slug)) {
          setCompareList(list.filter((x) => x !== slug));
          showToast('Removed from comparison');
        } else if (list.length >= 3) {
          showToast('Compare supports up to 3 cars at a time');
        } else {
          list.push(slug);
          setCompareList(list);
          showToast(`Added to compare (${list.length}/3)`);
        }
        return;
      }

      const rem = e.target.closest('[data-cmp-remove]');
      if (rem) {
        const slug = rem.dataset.cmpRemove;
        const next = getCompareList().filter((x) => x !== slug);
        setCompareList(next);
        const modal = $('#compare-modal');
        if (modal && !modal.hidden) {
          if (next.length >= 2) openCompareModal(next);
          else closeCompareModal();
        }
        return;
      }

      if (e.target.closest('#compare-clear')) {
        setCompareList([]);
        closeCompareModal();
        return;
      }

      if (e.target.closest('#compare-go')) {
        openCompareModal();
        return;
      }

      if (e.target.closest('#compare-close') || e.target.id === 'compare-modal') {
        closeCompareModal();
      }
    });

    syncCompareUI();
  }

  /* ------------------------------------------------------------ Cars Listing Filters & Sort */
  function initCarsListing() {
    const listing = $('.listing');
    if (!listing) return;
    const cars = pageData('af-cars-data') || [];
    const bySlug = new Map(cars.map((c) => [c.slug, c]));
    const grid = $('.results .grid', listing);
    const cards = $$('.card', grid);
    const countEl = $('#cars-count');
    const emptyEl = $('#cars-empty');

    const qInput = $('#car-search');
    const fuelSel = $('#f-fuel');
    const gearSel = $('#f-gear');
    const citySel = $('#f-city');
    const budgetSel = $('#f-budget');
    const sortSel = $('#f-sort');
    const availChk = $('#avail');
    const resetBtn = $('#cars-reset');
    const emptyResetBtn = $('#cars-empty-reset');
    const typeRadios = $$('input[name="t"]', listing);

    // Apply URL query parameters
    const params = new URLSearchParams(window.location.search);
    if (params.get('type')) {
      const r = $(`#t-${CSS.escape(params.get('type'))}`, listing);
      if (r) r.checked = true;
    }
    if (params.get('max') && budgetSel) {
      budgetSel.value = params.get('max');
    }
    if (params.get('q') && qInput) {
      qInput.value = params.get('q');
    }
    if (params.get('fuel') && fuelSel) {
      fuelSel.value = params.get('fuel');
    }
    if (params.get('avail') === '1' && availChk) {
      availChk.checked = true;
    }

    function currentType() {
      const checked = typeRadios.find((r) => r.checked);
      return checked ? checked.id.replace(/^t-/, '') : 'all';
    }

    function applyFilters() {
      const type = currentType();
      const q = (qInput ? qInput.value : '').trim().toLowerCase();
      const fuel = fuelSel ? fuelSel.value : 'all';
      const gear = gearSel ? gearSel.value : 'all';
      const city = citySel ? citySel.value : 'all';
      const maxPrice = budgetSel ? Number(budgetSel.value || 0) : 0;
      const availOnly = availChk ? availChk.checked : false;
      const sortBy = sortSel ? sortSel.value : 'default';

      // Sort cards in DOM
      const sorted = [...cards].sort((a, b) => {
        const ca = bySlug.get(a.dataset.slug);
        const cb = bySlug.get(b.dataset.slug);
        if (!ca || !cb) return 0;
        switch (sortBy) {
          case 'price-asc': return ca.price - cb.price;
          case 'price-desc': return cb.price - ca.price;
          case 'km-asc': return ca.km - cb.km;
          case 'year-desc': return cb.year - ca.year;
          case 'score-desc': return cb.score - ca.score;
          default: return ca.order - cb.order;
        }
      });
      sorted.forEach((card) => grid.appendChild(card));

      let shown = 0;
      sorted.forEach((card) => {
        const c = bySlug.get(card.dataset.slug);
        if (!c) return;
        let ok = true;
        if (type !== 'all' && c.type !== type) ok = false;
        if (availOnly && c.status !== 'available') ok = false;
        if (fuel !== 'all' && c.fuel !== fuel) ok = false;
        if (gear !== 'all' && !c.gear.toLowerCase().includes(gear.toLowerCase())) ok = false;
        if (city !== 'all' && c.city !== city) ok = false;
        if (maxPrice > 0 && c.price > maxPrice) ok = false;
        if (q) {
          const hay = `${c.title} ${c.variant} ${c.city} ${c.fuel} ${c.gear} ${(c.feats || []).join(' ')}`.toLowerCase();
          if (!hay.includes(q)) ok = false;
        }
        card.classList.toggle('is-hidden', !ok);
        if (ok) shown += 1;
      });

      if (countEl) countEl.textContent = String(shown);
      if (emptyEl) emptyEl.hidden = shown > 0;
      grid.hidden = shown === 0;

      const hasActive = type !== 'all' || q !== '' || fuel !== 'all' || gear !== 'all' || city !== 'all' || maxPrice > 0 || availOnly || sortBy !== 'default';
      if (resetBtn) resetBtn.hidden = !hasActive;
    }

    function resetFilters() {
      const allRadio = $('#t-all', listing);
      if (allRadio) allRadio.checked = true;
      if (qInput) qInput.value = '';
      if (fuelSel) fuelSel.value = 'all';
      if (gearSel) gearSel.value = 'all';
      if (citySel) citySel.value = 'all';
      if (budgetSel) budgetSel.value = '0';
      if (sortSel) sortSel.value = 'default';
      if (availChk) availChk.checked = false;
      applyFilters();
    }

    typeRadios.forEach((r) => r.addEventListener('change', applyFilters));
    [fuelSel, gearSel, citySel, budgetSel, sortSel, availChk].forEach((el) => {
      if (el) el.addEventListener('change', applyFilters);
    });
    if (qInput) qInput.addEventListener('input', applyFilters);
    if (resetBtn) resetBtn.addEventListener('click', resetFilters);
    if (emptyResetBtn) emptyResetBtn.addEventListener('click', resetFilters);

    applyFilters();

    if (params.get('compare')) {
      const cmpSlugs = params.get('compare').split(',').filter(Boolean).slice(0, 3);
      if (cmpSlugs.length >= 2) {
        setCompareList(cmpSlugs);
        openCompareModal(cmpSlugs);
      }
    }
  }

  /* ------------------------------------------------------------ Car Detail: EMI Calc & Keyboard Gallery */
  function initCarDetail() {
    const calc = $('#emi-calc');
    if (calc) {
      const price = Number(calc.dataset.price || 0);
      const downIn = $('#emi-down');
      const rateIn = $('#emi-rate');
      const tenureBtns = $$('[data-tenure]', calc);
      const downValEl = $('#emi-down-val');
      const rateValEl = $('#emi-rate-val');
      const monthlyEl = $('#emi-monthly');
      const headlineEl = $('#emi-headline');
      const subEl = $('#emi-headline-sub');
      const principalEl = $('#emi-principal');
      const interestEl = $('#emi-interest');
      const totalEl = $('#emi-total');
      const barPrincipal = $('#emi-bar-p');
      const barInterest = $('#emi-bar-i');

      let months = 60;

      function updateEmi() {
        const downPct = Number(downIn.value || 20) / 100;
        const rate = Number(rateIn.value || 9.5);
        const downAmt = Math.round(price * downPct);
        const principal = Math.max(0, price - downAmt);
        const monthly = calcEmi(price, rate, months, downPct);
        const totalPayable = monthly * months;
        const totalInterest = Math.max(0, totalPayable - principal);

        if (downValEl) downValEl.textContent = `${Math.round(downPct * 100)}% (${inr(downAmt)})`;
        if (rateValEl) rateValEl.textContent = `${rate.toFixed(2).replace(/\.00$/, '.0')}% p.a.`;
        if (monthlyEl) monthlyEl.textContent = `${inr(monthly)}/mo`;
        if (headlineEl) headlineEl.textContent = `${inr(monthly)}/month`;
        if (subEl) subEl.textContent = `With ${inr(downAmt)} down, ${rate.toFixed(1)}% interest, ${months} months`;
        if (principalEl) principalEl.textContent = inr(principal);
        if (interestEl) interestEl.textContent = inr(totalInterest);
        if (totalEl) totalEl.textContent = inr(totalPayable);

        const pShare = totalPayable > 0 ? (principal / totalPayable) * 100 : 100;
        if (barPrincipal) barPrincipal.style.width = `${pShare.toFixed(1)}%`;
        if (barInterest) barInterest.style.width = `${(100 - pShare).toFixed(1)}%`;
      }

      tenureBtns.forEach((btn) => {
        btn.addEventListener('click', () => {
          months = Number(btn.dataset.tenure);
          tenureBtns.forEach((b) => {
            const active = b === btn;
            b.classList.toggle('active', active);
            b.setAttribute('aria-pressed', active ? 'true' : 'false');
          });
          updateEmi();
        });
      });
      if (downIn) downIn.addEventListener('input', updateEmi);
      if (rateIn) rateIn.addEventListener('input', updateEmi);
      updateEmi();
    }

    // Keyboard navigation on gallery thumbs
    const gallery = $('.gallery');
    if (gallery) {
      const radios = $$('input[name="g"]', gallery);
      gallery.addEventListener('keydown', (e) => {
        if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return;
        const idx = radios.findIndex((r) => r.checked);
        if (idx < 0) return;
        const next = e.key === 'ArrowRight'
          ? (idx + 1) % radios.length
          : (idx - 1 + radios.length) % radios.length;
        radios[next].checked = true;
      });
    }
  }

  /* ------------------------------------------------------------ Events Listing: Search, Occasions & Budget Estimator */
  function initEventsPage() {
    const estimator = $('#event-estimator');
    if (!estimator) return;

    const vendors = pageData('af-vendors-data') || [];
    const bySlug = new Map(vendors.map((v) => [v.slug, v]));

    // Vendor search & city filter
    const vSearch = $('#v-search');
    const vCity = $('#v-city');
    const vReset = $('#v-reset');
    const vCards = $$('.vcard');
    const vSections = $$('section.cat');
    const vEmpty = $('#vendors-empty');

    function filterVendors() {
      const q = (vSearch ? vSearch.value : '').trim().toLowerCase();
      const city = vCity ? vCity.value : 'all';
      let totalShown = 0;

      vCards.forEach((card) => {
        const v = bySlug.get(card.dataset.slug);
        if (!v) return;
        let ok = true;
        if (city !== 'all' && !v.areas.toLowerCase().includes(city.toLowerCase())) ok = false;
        if (q) {
          const hay = `${v.name} ${v.tag} ${v.catName} ${v.areas} ${(v.items || []).join(' ')}`.toLowerCase();
          if (!hay.includes(q)) ok = false;
        }
        card.classList.toggle('is-hidden', !ok);
        if (ok) totalShown += 1;
      });

      vSections.forEach((sec) => {
        const hasVisible = $$('.vcard:not(.is-hidden)', sec).length > 0;
        sec.hidden = !hasVisible;
      });

      if (vEmpty) vEmpty.hidden = totalShown > 0;
      if (vReset) vReset.hidden = q === '' && city === 'all';
    }

    if (vSearch) vSearch.addEventListener('input', filterVendors);
    if (vCity) vCity.addEventListener('change', filterVendors);
    if (vReset) {
      vReset.addEventListener('click', () => {
        if (vSearch) vSearch.value = '';
        if (vCity) vCity.value = 'all';
        filterVendors();
      });
    }

    // Event Budget Estimator
    const guestRange = $('#est-guests');
    const guestNum = $('#est-guests-num');
    const selects = $$('.est-cat-select', estimator);
    const linesEl = $('#est-lines');
    const totalEl = $('#est-total');
    const advEl = $('#est-advance');
    const applyBtn = $('#est-apply');

    function calcVendorLine(v, pkgIdx, guests) {
      const pkg = v.pk[pkgIdx];
      if (!pkg) return null;
      const [pkgName, price, unit] = pkg;
      let cost = price;
      let note = unit;
      if (unit === 'per plate' || unit === 'per guest') {
        cost = price * guests;
        note = `${inr(price)} × ${guests} guests`;
      } else if (unit === 'per kg') {
        const kg = Math.max(1, Math.min(20, Math.round(guests / 25)));
        cost = price * kg;
        note = `${inr(price)}/kg × ~${kg} kg`;
      }
      return {
        cat: v.catName,
        vendor: v.name,
        pkgName,
        cost,
        note,
      };
    }

    function updateEstimator() {
      const guests = Math.max(10, Math.min(2000, Number(guestNum.value || 200)));
      if (guestRange) guestRange.value = String(guests);
      const breakdown = [];
      let total = 0;

      selects.forEach((sel) => {
        const val = sel.value;
        if (!val) return;
        const [slug, idxStr] = val.split('::');
        const v = bySlug.get(slug);
        if (!v) return;
        const line = calcVendorLine(v, Number(idxStr || 0), guests);
        if (line) {
          breakdown.push(line);
          total += line.cost;
        }
      });

      if (!breakdown.length) {
        linesEl.innerHTML = '<p class="small" style="margin:0">Pick at least one package on the left to see an itemized estimate.</p>';
      } else {
        linesEl.innerHTML = breakdown.map((b) => `
          <div class="est-line">
            <div><strong>${esc(b.vendor)}</strong><span class="small">${esc(b.cat)} · ${esc(b.pkgName)} (${esc(b.note)})</span></div>
            <b>${inr(b.cost)}</b>
          </div>`).join('');
      }
      totalEl.textContent = inr(total);
      advEl.textContent = inr(Math.round(total * 0.3));
      return { guests, breakdown, total };
    }

    if (guestRange && guestNum) {
      guestRange.addEventListener('input', () => {
        guestNum.value = guestRange.value;
        updateEstimator();
      });
      guestNum.addEventListener('input', updateEstimator);
    }
    selects.forEach((s) => s.addEventListener('change', updateEstimator));

    // Apply estimator choices into #plan form
    const planForm = $('#plan form');
    function syncPlanFromEstimator(scroll = true) {
      const { guests, breakdown, total } = updateEstimator();
      if (!planForm) return;
      const gInput = $('#p-guests', planForm);
      if (gInput) gInput.value = String(guests);

      const selectedCats = new Set(breakdown.map((b) => b.cat));
      $$('input[name="svc"]', planForm).forEach((chk) => {
        chk.checked = selectedCats.has(chk.value);
      });

      const notesEl = $('#p-notes', planForm);
      if (notesEl && breakdown.length) {
        const summary = breakdown.map((b) => `- ${b.cat}: ${b.vendor} (${b.pkgName}) ~ ${inr(b.cost)}`).join('\n');
        notesEl.value = `Estimated budget (${guests} guests, approx. ${inr(total)}):\n${summary}`;
      }
      if (scroll) {
        $('#plan').scrollIntoView({ behavior: 'smooth' });
        showToast('Estimate applied to your enquiry form');
      }
    }

    if (applyBtn) applyBtn.addEventListener('click', () => syncPlanFromEstimator(true));

    // Occasion quick-load buttons
    $$('[data-occ-load]').forEach((btn) => {
      btn.addEventListener('click', () => {
        const occName = btn.dataset.occLoad;
        const cats = (btn.dataset.occCats || '').split(',').filter(Boolean);
        const defaultGuests = Number(btn.dataset.occGuests || 150);

        if (guestNum && guestRange) {
          guestNum.value = String(defaultGuests);
          guestRange.value = String(defaultGuests);
        }
        selects.forEach((sel) => {
          const catName = sel.dataset.catName;
          if (cats.includes(catName)) {
            if (!sel.value && sel.options.length > 1) sel.selectedIndex = 1;
          } else {
            sel.value = '';
          }
        });
        updateEstimator();

        if (planForm) {
          const occSel = $('#p-occ', planForm);
          if (occSel) occSel.value = occName;
          $$('input[name="svc"]', planForm).forEach((chk) => {
            chk.checked = cats.some((c) => chk.value.toLowerCase().includes(c.toLowerCase()) || c.toLowerCase().includes(chk.value.toLowerCase()));
          });
          const gInput = $('#p-guests', planForm);
          if (gInput) gInput.value = String(defaultGuests);
        }

        estimator.scrollIntoView({ behavior: 'smooth' });
        showToast(`Loaded "${occName}" preset`);
      });
    });

    // Handle URL query params from homepage or shortlist drawer
    const params = new URLSearchParams(window.location.search);
    if (params.get('guests') && guestNum && guestRange) {
      guestNum.value = params.get('guests');
      guestRange.value = params.get('guests');
      const pGuests = $('#p-guests');
      if (pGuests) pGuests.value = params.get('guests');
    }
    if (params.get('occ')) {
      const pOcc = $('#p-occ');
      if (pOcc) pOcc.value = params.get('occ');
    }
    if (params.get('svcs') && planForm) {
      const svcs = params.get('svcs').split(',');
      $$('input[name="svc"]', planForm).forEach((chk) => {
        if (svcs.includes(chk.value)) chk.checked = true;
      });
    }
    if (params.get('vendors') && planForm) {
      const notesEl = $('#p-notes', planForm);
      if (notesEl) notesEl.value = `Shortlisted vendors: ${params.get('vendors')}`;
    }

    updateEstimator();
  }

  /* ------------------------------------------------------------ Vendor Detail: Interactive Package & Quote Calc */
  function initVendorDetail() {
    const vQuote = $('#vendor-quote');
    const pkgSelect = $('#e-pkg');
    const guestsIn = $('#e-guests');
    if (!vQuote || !pkgSelect) return;

    const vData = pageData('af-vendor-data');
    if (!vData) return;

    const addonChecks = $$('.addon-chk', vQuote);
    const totalEl = $('#vq-total');
    const advEl = $('#vq-advance');
    const noteEl = $('#vq-note');
    const pkgCards = $$('.pkg');

    function parseAddon(addonStr, guests) {
      const digits = addonStr.replace(/,/g, '').match(/\d+/);
      if (!digits) return 0;
      const amt = Number(digits[0]);
      if (addonStr.includes('per guest')) return amt * guests;
      return amt;
    }

    function updateVendorQuote() {
      const idx = pkgSelect.selectedIndex;
      const guests = Math.max(10, Number((guestsIn && guestsIn.value) || vData.defaultGuests || 150));
      let base = 0;
      let desc = 'Select a package to preview an estimate';

      if (idx >= 0 && idx < vData.pk.length) {
        const [name, price, unit] = vData.pk[idx];
        if (unit === 'per plate' || unit === 'per guest') {
          base = price * guests;
          desc = `${name}: ${inr(price)} × ${guests} guests`;
        } else if (unit === 'per kg') {
          const kg = Math.max(1, Math.min(20, Math.round(guests / 25)));
          base = price * kg;
          desc = `${name}: ${inr(price)}/kg × ~${kg} kg`;
        } else {
          base = price;
          desc = `${name}: ${inr(price)} (${unit})`;
        }
      }

      let addonTotal = 0;
      const pickedAddons = [];
      addonChecks.forEach((chk) => {
        if (chk.checked) {
          addonTotal += parseAddon(chk.dataset.price || '', guests);
          pickedAddons.push(chk.value);
        }
      });

      const total = base + addonTotal;
      if (totalEl) totalEl.textContent = total > 0 ? inr(total) : 'Custom';
      if (advEl) advEl.textContent = total > 0 ? inr(Math.round(total * 0.3)) : '—';
      if (noteEl) {
        noteEl.textContent = pickedAddons.length ? `${desc} + ${pickedAddons.length} add-on(s)` : desc;
      }

      pkgCards.forEach((card, i) => card.classList.toggle('is-selected', i === idx));
    }

    $$('[data-choose-pkg]').forEach((btn) => {
      btn.addEventListener('click', (e) => {
        const idx = Number(btn.dataset.choosePkg || 0);
        if (idx >= 0 && idx < pkgSelect.options.length) {
          pkgSelect.selectedIndex = idx;
          updateVendorQuote();
          showToast(`Selected ${vData.pk[idx][0]}`);
        }
      });
    });

    pkgSelect.addEventListener('change', updateVendorQuote);
    if (guestsIn) guestsIn.addEventListener('input', updateVendorQuote);
    addonChecks.forEach((c) => c.addEventListener('change', updateVendorQuote));
    updateVendorQuote();
  }

  /* ------------------------------------------------------------ Home Page: Quick Finder + Sell/Trade-In Valuation */
  function initHomeWidgets() {
    // Quick Finder tabs
    const finder = $('#quick-finder');
    if (finder) {
      const tabs = $$('[data-finder-tab]', finder);
      const panels = $$('[data-finder-panel]', finder);
      tabs.forEach((tab) => {
        tab.addEventListener('click', () => {
          const target = tab.dataset.finderTab;
          tabs.forEach((t) => {
            const active = t === tab;
            t.classList.toggle('active', active);
            t.setAttribute('aria-selected', active ? 'true' : 'false');
          });
          panels.forEach((p) => {
            p.hidden = p.dataset.finderPanel !== target;
          });
        });
      });

      const carFinderForm = $('#qf-cars-form');
      if (carFinderForm) {
        carFinderForm.addEventListener('submit', (e) => {
          e.preventDefault();
          const fd = new FormData(carFinderForm);
          const q = new URLSearchParams();
          if (fd.get('type') && fd.get('type') !== 'all') q.set('type', fd.get('type'));
          if (fd.get('max') && fd.get('max') !== '0') q.set('max', fd.get('max'));
          if (fd.get('q')) q.set('q', fd.get('q').toString().trim());
          window.location.href = `${ROOT}cars.html${q.toString() ? '?' + q.toString() : ''}`;
        });
      }

      const evFinderForm = $('#qf-events-form');
      if (evFinderForm) {
        evFinderForm.addEventListener('submit', (e) => {
          e.preventDefault();
          const fd = new FormData(evFinderForm);
          const q = new URLSearchParams();
          if (fd.get('occ')) q.set('occ', fd.get('occ'));
          if (fd.get('guests')) q.set('guests', fd.get('guests'));
          window.location.href = `${ROOT}events.html?${q.toString()}#plan`;
        });
      }
    }

    // Sell / Trade-In Valuation Estimator
    const valBox = $('#sell-estimator');
    if (valBox) {
      const typeSel = $('#se-type');
      const yearSel = $('#se-year');
      const kmSel = $('#se-km');
      const fuelSel = $('#se-fuel');
      const condSel = $('#se-cond');
      const outRange = $('#se-range');
      const applyBtn = $('#se-apply');

      const basePrice = { hatchback: 720000, sedan: 980000, suv: 1480000, muv: 1350000 };
      const condMul = { excellent: 1.05, good: 0.94, fair: 0.8 };

      function computeValuation() {
        const base = basePrice[typeSel.value] || 900000;
        const age = Math.max(1, 2026 - Number(yearSel.value || 2020));
        const ageFactor = Math.max(0.4, Math.pow(0.91, age));
        const km = Number(kmSel.value || 40000);
        const kmFactor = Math.max(0.72, 1 - (km / 100000) * 0.22);
        const fuelFactor = fuelSel.value === 'Diesel' ? 1.07 : 1.0;
        const cFactor = condMul[condSel.value] || 0.94;

        const mid = Math.round((base * ageFactor * kmFactor * fuelFactor * cFactor) / 5000) * 5000;
        const low = Math.max(150000, mid - 35000);
        const high = mid + 35000;
        outRange.textContent = `${inr(low)} – ${inr(high)}`;
        return { low, high };
      }

      [typeSel, yearSel, kmSel, fuelSel, condSel].forEach((el) => {
        if (el) el.addEventListener('change', computeValuation);
      });
      computeValuation();

      if (applyBtn) {
        applyBtn.addEventListener('click', () => {
          const { low, high } = computeValuation();
          const topic = $('#c-topic');
          const msg = $('#c-msg');
          if (topic) topic.value = 'Selling my car';
          if (msg) {
            msg.value = `Looking for a valuation/sale quote for my ${yearSel.value} ${typeSel.options[typeSel.selectedIndex].text} (${fuelSel.value}, ~${inr(kmSel.value, false)} km, ${condSel.value} condition). Instant estimate: ${inr(low)} – ${inr(high)}.`;
          }
          const contactSec = $('#contact');
          if (contactSec) contactSec.scrollIntoView({ behavior: 'smooth' });
          const nameIn = $('#c-name');
          if (nameIn) setTimeout(() => nameIn.focus(), 350);
          showToast('Valuation details added to contact form');
        });
      }
    }
  }

  /* ------------------------------------------------------------ Boot */
  document.addEventListener('DOMContentLoaded', () => {
    initTheme();
    initShortlist();
    initShareButtons();
    initBackToTop();
    initForms();
    initCompare();
    initCarsListing();
    initCarDetail();
    initEventsPage();
    initVendorDetail();
    initHomeWidgets();
  });
})();
