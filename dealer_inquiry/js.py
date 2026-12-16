"""JavaScript run inside the page. Each snippet is a single arrow function for page.evaluate.

All snippets walk open shadow roots too, because several dealer platforms render their
lead forms inside web components.
"""

PRELUDE = r"""
const deepAll = (root, out = []) => {
  const els = root.querySelectorAll('*');
  for (const el of els) { out.push(el); if (el.shadowRoot) deepAll(el.shadowRoot, out); }
  return out;
};
const isVis = (el) => {
  if (!el || !el.getBoundingClientRect) return false;
  const r = el.getBoundingClientRect();
  if (r.width < 2 || r.height < 2) return false;
  const s = getComputedStyle(el);
  if (s.visibility === 'hidden' || s.display === 'none' || parseFloat(s.opacity) < 0.05) return false;
  return true;
};
const txt = (el) => ((el && (el.innerText || el.textContent)) || '').replace(/\s+/g, ' ').trim();
"""

# Text of the whole document including open shadow roots.
DEEP_TEXT = "() => {" + PRELUDE + r"""
  const parts = [document.body ? document.body.innerText : ''];
  for (const el of deepAll(document)) { if (el.shadowRoot) parts.push(el.shadowRoot.textContent || ''); }
  return parts.join('\n').replace(/[ \t]+/g, ' ');
}"""

# Every link on the page, visible or not (navigation menus are often collapsed).
COLLECT_LINKS = "() => {" + PRELUDE + r"""
  const out = [];
  let i = 0;
  for (const a of deepAll(document)) {
    if (a.tagName !== 'A' || !a.href) continue;
    let card = a.closest('article, li, [class*="vehicle"], [class*="card"], [class*="result"], [class*="srp"]');
    out.push({
      href: a.href,
      text: txt(a).slice(0, 120),
      aria: (a.getAttribute('aria-label') || a.getAttribute('title') || '').slice(0, 120),
      visible: isVis(a),
      card: card ? txt(card).slice(0, 400) : '',
      order: i++,
    });
  }
  return out;
}"""

SCROLL_PAGE = r"""async () => {
  const sleep = (ms) => new Promise(r => setTimeout(r, ms));
  let last = 0;
  for (let i = 0; i < 8; i++) {
    window.scrollBy(0, Math.max(600, window.innerHeight * 0.9));
    await sleep(500);
    const h = document.body ? document.body.scrollHeight : 0;
    if (window.scrollY + window.innerHeight >= h - 5 && h === last) break;
    last = h;
  }
  window.scrollTo(0, 0);
  await sleep(300);
}"""

# Close pop-ups that sit on top of the page. Only clicks close/decline style controls that
# live inside a fixed-position layer or a dialog, so it never clicks page content.
DISMISS_OVERLAYS = "() => {" + PRELUDE + r"""
  const word = /^(no,? thanks?|no thank you|close|close dialog|close modal|dismiss|reject all|reject|decline|decline all|deny|deny (targeting|marketing|all|non-essential) cookies|reject (all|non-essential) cookies|not now|maybe later|continue to (the )?site|skip|got it|ok|×|✕|✖|x)$/i;
  let clicked = [];
  for (const el of deepAll(document)) {
    if (!/^(BUTTON|A|SPAN|DIV|I|SVG)$/i.test(el.tagName) && el.getAttribute('role') !== 'button') continue;
    const t = txt(el).slice(0, 40);
    const a = (el.getAttribute('aria-label') || el.getAttribute('title') || '').trim();
    if (!(word.test(t) || /^(close|dismiss)/i.test(a))) continue;
    if (!isVis(el)) continue;
    let p = el, overlay = false;
    for (let i = 0; i < 20 && p && p.nodeType === 1; i++) {
      const s = getComputedStyle(p);
      if (s.position === 'fixed' || p.getAttribute('role') === 'dialog' || p.getAttribute('aria-modal') === 'true') { overlay = true; break; }
      p = p.parentElement;
    }
    if (!overlay) continue;
    // Never close something that holds a lead form we might want.
    let host = el.closest('[role=dialog], [aria-modal=true], .modal, [class*="modal"]');
    if (host && host.querySelector('input[type=email], input[name*=mail i]')) continue;
    try { el.click(); clicked.push(t || a); } catch (e) {}
    if (clicked.length >= 6) break;
  }
  return clicked;
}"""

# Find candidate lead forms in this document (one frame). Tags elements with data-dli
# attributes so Playwright can target them, and returns a description of each candidate.
FIND_FORMS = "(token) => {" + PRELUDE + r"""
  const labelFor = (el) => {
    let t = '';
    try {
      if (el.id) {
        const root = el.getRootNode();
        const l = root.querySelector('label[for="' + CSS.escape(el.id) + '"]');
        if (l) t += ' ' + txt(l);
      }
    } catch (e) {}
    const pl = el.closest('label'); if (pl) t += ' ' + txt(pl);
    const lb = el.getAttribute('aria-labelledby');
    if (lb) for (const id of lb.split(/\s+/)) { const x = document.getElementById(id); if (x) t += ' ' + txt(x); }
    if (!t.trim()) {
      const p = el.previousElementSibling;
      if (p && txt(p).length < 60) t += ' ' + txt(p);
      else if (el.parentElement && el.parentElement.previousElementSibling) {
        const pp = el.parentElement.previousElementSibling; if (txt(pp).length < 60) t += ' ' + txt(pp);
      }
    }
    return t;
  };
  const desc = (el) => [el.getAttribute('name'), el.id, el.getAttribute('placeholder'), el.getAttribute('aria-label'),
      el.getAttribute('autocomplete'), el.getAttribute('title'), el.getAttribute('data-name'), labelFor(el)]
      .filter(Boolean).join(' ').toLowerCase().replace(/\s+/g, ' ').slice(0, 300);
  const classify = (el) => {
    const tag = el.tagName.toLowerCase();
    const type = (el.getAttribute('type') || 'text').toLowerCase();
    const d = desc(el);
    if (type === 'password') return 'password';
    if (['hidden', 'submit', 'button', 'image', 'reset', 'file'].includes(type)) return null;
    if (type === 'checkbox') return 'checkbox';
    if (type === 'radio') return 'radio';
    if (tag === 'select') return 'select';
    // date pickers: Dealer.com test-drive forms even name their "Best Date" field "comments"
    if (type === 'date') return 'date_native';
    if (type === 'datetime-local') return 'datetime_native';
    if (type === 'time') return 'time_native';
    const cls = (typeof el.className === 'string' ? el.className : '').toLowerCase();
    if (/\bdate\b|datepicker/.test(cls) || /mm\/dd|dd\/mm|yyyy/.test((el.getAttribute('placeholder') || '').toLowerCase()) ||
        /\b(preferred|best|appointment|visit)\s+date\b|^date\b/.test(d)) return 'date';
    if (type === 'search' || /\bsearch\b|keyword/.test(d)) return 'search';
    if (type === 'email' || /e-?mail/.test(d)) return 'email';
    // ZIP before phone: ZIP inputs often use type=tel to get a numeric keypad
    if (/zip|postal/.test(d) && !/phone/.test(d)) return 'zip';
    if (type === 'tel' || /phone|\btel\b|mobile|\bcell/.test(d)) return 'phone';
    if (/middle|\bmname|\bm_name|\bmi\b|suffix|prefix|salutation/.test(d)) return 'other';
    if (/full[\s_-]?name|your name|^name\b|contact[\s_-]?name/.test(d) && !/first|last/.test(d)) return 'name';
    if (/first|\bfname|f_name|given/.test(d)) return 'first';
    if (/last|\blname|l_name|surname|family/.test(d)) return 'last';
    if (tag === 'textarea' || /comment|message|question|\bnotes?\b/.test(d)) return 'comments';
    if (/(^|[^a-z])name/.test(d) && !/user|company|dealer|business|vehicle|trade|nick/.test(d)) return 'name';
    return 'other';
  };
  const FIELD_TAGS = new Set(['INPUT', 'SELECT', 'TEXTAREA']);
  const all = deepAll(document);
  const fields = all.filter(el => FIELD_TAGS.has(el.tagName) && !el.disabled);
  const visFields = fields.filter(el => {
    const type = (el.getAttribute('type') || '').toLowerCase();
    // custom checkboxes/radios are often visually hidden behind a styled label
    if (type === 'checkbox' || type === 'radio') return isVis(el) || isVis(el.closest('label') || el.parentElement);
    return isVis(el);
  });
  const emails = visFields.filter(el => classify(el) === 'email');
  const countIn = (c) => visFields.filter(f => c.contains(f));
  const seen = new Set();
  const out = [];
  let ci = 0;
  for (const em of emails) {
    let c = null;
    const f = em.closest('form');
    if (f && countIn(f).length <= 25) c = f;
    if (!c) {
      let p = em.parentElement;
      for (let i = 0; i < 14 && p; i++) {
        const n = countIn(p).length;
        const hasBtn = p.querySelector('button, input[type=submit], input[type=button], [role=button]');
        if (n >= 3 && hasBtn) { c = p; break; }
        p = p.parentElement;
      }
    }
    if (!c || seen.has(c)) continue;
    seen.add(c);
    const inC = countIn(c);
    const kinds = {};
    const fl = [];
    let j = 0;
    const cid = token + '-' + (ci++);
    c.setAttribute('data-dli-form', cid);
    for (const el of inC) {
      const k = classify(el);
      if (!k) continue;
      kinds[k] = (kinds[k] || 0) + 1;
      const fid = cid + '-' + (j++);
      el.setAttribute('data-dli', fid);
      const info = {
        sel: '[data-dli="' + fid + '"]', kind: k, tag: el.tagName.toLowerCase(),
        type: (el.getAttribute('type') || '').toLowerCase(), name: el.getAttribute('name') || '',
        desc: desc(el).slice(0, 160), required: el.required || el.getAttribute('aria-required') === 'true' || /\*/.test(labelFor(el)),
        value: el.value || '', checked: !!el.checked, visible: isVis(el),
      };
      if (el.tagName === 'SELECT') info.options = [...el.options].slice(0, 40).map(o => ({value: o.value, text: txt(o).slice(0, 60)}));
      fl.push(info);
    }
    // the submit control
    const btns = deepAll(c).filter(b => (b.tagName === 'BUTTON' || (b.tagName === 'INPUT' && /submit|button|image/i.test(b.type)) || b.getAttribute('role') === 'button' || (b.tagName === 'A' && /btn|button|submit/i.test(b.className || ''))) && isVis(b));
    let best = null, bestScore = -99;
    btns.forEach((b, bi) => {
      const t = (txt(b) || b.value || b.getAttribute('aria-label') || '').toLowerCase().slice(0, 60);
      let s = 0;
      if ((b.getAttribute('type') || '').toLowerCase() === 'submit') s += 5;
      if (/submit|send|get|request|check|confirm|contact|inquire|ask|continue|next|go\b|reveal|unlock|schedule/.test(t)) s += 4;
      if (/close|cancel|back|reset|clear|chat|text us|call|previous|login|sign in|search/.test(t)) s -= 10;
      s -= bi * 0.01;  // on a tie, the earlier button wins
      if (s > bestScore) { bestScore = s; best = b; best._t = t; }
    });
    let submit = null;
    if (best && bestScore > 0) { best.setAttribute('data-dli-submit', cid); submit = {sel: '[data-dli-submit="' + cid + '"]', text: best._t}; }
    // context around the form, for telling a vehicle inquiry from a generic contact form
    let ctx = txt(c).slice(0, 1500);
    let p = c.parentElement;
    for (let i = 0; i < 3 && p; i++) { const h = p.querySelector('h1,h2,h3,h4,[class*=title i],[class*=header i]'); if (h) ctx = txt(h).slice(0, 200) + ' ' + ctx; p = p.parentElement; }
    const r = c.getBoundingClientRect();
    out.push({id: cid, sel: '[data-dli-form="' + cid + '"]', tag: c.tagName.toLowerCase(), kinds, fields: fl, submit,
              context: ctx.toLowerCase().slice(0, 1800), inDialog: !!c.closest('[role=dialog],[aria-modal=true],.modal,[class*=modal i]'),
              area: Math.round(r.width * r.height), action: c.getAttribute('action') || ''});
  }
  return out;
}"""

# Clickable calls to action on a vehicle page, in priority order.
FIND_CTAS = "([token, pats, exclude]) => {" + PRELUDE + r"""
  const res = pats.map(p => new RegExp(p, 'i'));
  const ex = new RegExp(exclude, 'i');
  const out = [];
  let k = 0;
  const seen = new Set();
  for (const el of deepAll(document)) {
    let isClick = el.tagName === 'BUTTON' || el.tagName === 'A' || el.getAttribute('role') === 'button' ||
                  (el.tagName === 'INPUT' && /button|submit/i.test(el.type));
    if (!isClick && /^(DIV|SPAN|LI|P|IMG)$/.test(el.tagName) && el.childElementCount <= 4) {
      // some widgets draw their buttons as plain divs with a click handler; cheap text test first
      const raw = (el.textContent || el.getAttribute('alt') || '').replace(/\s+/g, ' ').trim();
      if (raw && raw.length <= 60 && res.some(r => r.test(raw)) && !ex.test(raw)) {
        isClick = el.hasAttribute('onclick') || el.hasAttribute('tabindex') || getComputedStyle(el).cursor === 'pointer';
      }
    }
    if (!isClick || !isVis(el)) continue;
    const img = el.querySelector && el.querySelector('img[alt]');
    // image buttons ("I'M INTERESTED" drawn in a picture) only carry their words in the alt text
    const t = (txt(el) || el.value || el.getAttribute('aria-label') || el.getAttribute('title') ||
               (img && !/^https?:|\.(png|jpe?g|gif|svg|webp)$/i.test(img.alt) ? img.alt : '') || '').slice(0, 80);
    const href = el.getAttribute('href') || el.getAttribute('data-href') || '';
    const hrefWords = href.replace(/^https?:\/\/[^\/]+/i, '').replace(/[\/_\-.?=&#]+/g, ' ');
    if (!t && !hrefWords.trim()) continue;
    if (t && (t.length > 60 || ex.test(t))) continue;
    if (/^(tel|mailto|sms):/i.test(href)) continue;
    // a lead form's own submit button is not a call to action: pressing it would send an empty form
    let fm = el.closest('form');
    if (!fm) {
      let a = el.parentElement;
      for (let up = 0; a && up < 5 && a !== document.body; up++, a = a.parentElement) {
        const vis = [...a.querySelectorAll('input:not([type=hidden]):not([type=checkbox]):not([type=radio]),textarea')].filter(isVis);
        if (vis.length >= 2) { fm = a; break; }
      }
    }
    if (fm && fm.querySelector('input[type=email],input[name*=mail i],input[id*=mail i]') &&
        fm.querySelectorAll('input,select,textarea').length < 25) continue;
    let pri = t ? res.findIndex(r => r.test(t)) : -1;
    if (pri < 0 && !t && hrefWords.trim() && !ex.test(hrefWords)) pri = res.findIndex(r => r.test(hrefWords));
    if (pri < 0) continue;
    if (t && hrefWords.trim() && !ex.test(hrefWords)) {  // "Schedule Test Drive" picture that opens the e-price form
      const hp = res.findIndex(r => r.test(hrefWords));
      if (hp >= 0 && hp < pri) pri = hp;
    }
    const key = pri + '|' + (t || hrefWords).toLowerCase();
    if (seen.has(key)) continue;
    seen.add(key);
    const id = token + '-' + (k++);
    el.setAttribute('data-dli-cta', id);
    const r = el.getBoundingClientRect();
    out.push({sel: '[data-dli-cta="' + id + '"]', text: t || hrefWords.trim().slice(0, 60), pri, href: el.href || href,
              target: el.getAttribute('target') || '', top: Math.round(r.top + window.scrollY)});
  }
  out.sort((a, b) => a.pri - b.pri || a.top - b.top);
  return out;
}"""

# Validation errors shown inside or right next to a form.
FORM_ERRORS = "(sel) => {" + PRELUDE + r"""
  const c = document.querySelector(sel);
  if (!c) return {gone: true, visible: false, errors: [], invalid: []};
  const scope = c.parentElement || c;
  const errors = [];
  for (const el of deepAll(scope)) {
    const cls = (typeof el.className === 'string' ? el.className : '') + ' ' + (el.getAttribute('role') || '');
    if (!/error|invalid|validation|alert|warning/i.test(cls)) continue;
    if (!isVis(el)) continue;
    const t = txt(el);
    if (t && t.length < 200 && !errors.includes(t)) errors.push(t);
    if (errors.length > 8) break;
  }
  const invalid = [...c.querySelectorAll('[aria-invalid=true], :invalid')].filter(isVis)
      .map(e => e.getAttribute('name') || e.id || e.tagName).slice(0, 10);
  return {gone: false, visible: isVis(c), errors, invalid};
}"""

# Native form submit fallback, used only when clicking the button fails.
REQUEST_SUBMIT = r"""(sel) => {
  const c = document.querySelector(sel);
  if (!c) return 'no-container';
  const f = c.tagName === 'FORM' ? c : c.querySelector('form') || c.closest('form');
  if (!f) return 'no-form-element';
  if (f.requestSubmit) f.requestSubmit(); else f.submit();
  return 'requestSubmit';
}"""

SITE_FACTS = r"""() => {
  const ld = [...document.querySelectorAll('script[type="application/ld+json"]')].map(s => s.textContent).join('\n');
  const foot = [...document.querySelectorAll('footer, [class*=footer i], [class*=address i], address, [itemprop=address]')]
      .map(e => e.innerText || '').join('\n');
  const body = document.body ? document.body.innerText : '';
  return {ld: ld.slice(0, 200000), footer: foot.slice(0, 20000), body: body.slice(0, 200000),
          title: document.title || '', html: document.documentElement.outerHTML.slice(0, 600000)};
}"""

# What sits on top of an element's centre point (to explain a click that times out).
WHAT_COVERS = "(sel) => {" + PRELUDE + r"""
  const el = document.querySelector(sel);
  if (!el) return {found: false};
  el.scrollIntoView({block: 'center'});
  const r = el.getBoundingClientRect();
  const x = r.left + r.width / 2, y = r.top + r.height / 2;
  const top = document.elementFromPoint(x, y);
  const disabled = !!(el.disabled || el.getAttribute('aria-disabled') === 'true');
  if (!top || top === el || el.contains(top)) return {found: true, covered: false, disabled};
  const d = (e) => e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + (typeof e.className === 'string' && e.className ? '.' + e.className.trim().split(/\s+/).slice(0, 2).join('.') : '');
  // climb to the outermost fixed/sticky layer that holds the covering element
  let layer = top, p = top;
  for (let i = 0; i < 25 && p && p.nodeType === 1; i++) {
    const s = getComputedStyle(p);
    if (s.position === 'fixed' || s.position === 'sticky') layer = p;
    p = p.parentElement;
  }
  const form = el.closest('form') || el.parentElement;
  const safeToHide = !layer.contains(el) && !(form && layer.contains(form));
  if (safeToHide) layer.setAttribute('data-dli-cover', '1');
  return {found: true, covered: true, disabled, by: d(top), layer: d(layer), text: txt(layer).slice(0, 80), safeToHide};
}"""

HIDE_COVER = r"""() => { const n = document.querySelectorAll('[data-dli-cover]');
  n.forEach(e => { e.style.setProperty('visibility', 'hidden', 'important'); e.style.setProperty('pointer-events', 'none', 'important'); });
  return n.length; }"""

DOM_CLICK = r"""(sel) => { const el = document.querySelector(sel); if (!el) return false; el.click(); return true; }"""
