/* 2027 Healthcare Real Estate Outlook campaign: the ad review page (copied from sl-transition/live/review.js).

   What this script does
   - Draws each ad as live HTML (the same markup and styles the PNGs are built from), each in its own shadow root so
     the ad's styles and the page's styles can't touch each other. The PNG stays in place until the live ad is ready,
     and stays for good if anything fails.
   - Sizes headlines to their box and keeps single words off their own line, with the generator's own code.
   - Request an edit: sends the ad's wording and the typed request to the edit API (Claude), applies the answer,
     re-fits the ad and saves it for everyone. Undo puts the previous wording back.
   - The LinkedIn intro text and headlines can also be edited by hand: click the text, type, press Enter or click away.
     Hand edits save and undo the same way as AI edits.
   - Download: renders a 1200 x 1200 PNG from the live ad. Download all: a ZIP of every ad that hasn't been removed,
     with a CSV of the current copy.
   Review state (approve, needs changes, note, remove, wording) is one record per ad in /api/campaigns. */
(function () {
  'use strict';
  var body = document.body, API = body.dataset.reviewApi, C = body.dataset.reviewKey, EDIT = body.dataset.editApi, NK = 'boldt-review-name';
  var $ = function (i) { return document.getElementById(i); };
  var items = {}, mounted = {};
  var cards = [].slice.call(document.querySelectorAll('article.ad'));
  var CSS = {};
  [].forEach.call(document.querySelectorAll('script[data-adcss]'), function (s) { CSS[s.dataset.adcss] = s.textContent; });
  var SAFARI = /^((?!chrome|android|crios|fxios|edg).)*safari/i.test(navigator.userAgent);
  var CAN_LIVE = !!(document.body.attachShadow && window.Promise && window.ResizeObserver);
  var MAX_REQ = 600, MAX_HIST = 3;

  /* ---------------------------------------------------------------- text measuring (generator code) */
  
var SKIP={SCRIPT:1,STYLE:1,SELECT:1,OPTION:1,TEXTAREA:1,INPUT:1,SVG:1,svg:1,NOSCRIPT:1,TITLE:1,HEAD:1,IMG:1};
function isInline(el){var d=getComputedStyle(el).display;return d==='inline';}
function segsOf(E){var segs=[[]];
  (function walk(n){for(var c=n.firstChild;c;c=c.nextSibling){
    if(c.nodeType===3){if(/\S/.test(c.nodeValue.replace(/ /g,'x')))segs[segs.length-1].push(c);}
    else if(c.nodeType===1){if(SKIP[c.tagName])continue; if(c.tagName==='BR'){segs.push([]);} else if(isInline(c)){walk(c);} else {segs.push([]);}}
  }})(E);
  return segs.filter(function(s){return s.length;});}
function blocksIn(root){var out=[],all=root.querySelectorAll('*'),list=[root].concat([].slice.call(all));
  list.forEach(function(E){if(E.nodeType!==1||SKIP[E.tagName]||E.closest('svg,select,script,style'))return; if(E!==root&&isInline(E))return;
    for(var c=E.firstChild;c;c=c.nextSibling){if((c.nodeType===3&&/\S/.test(c.nodeValue.replace(/ /g,'x')))||(c.nodeType===1&&!SKIP[c.tagName]&&c.tagName!=='BR'&&isInline(c)&&/\S/.test(c.textContent))){out.push(E);break;}}});
  return out;}
function linesOf(seg){var parts=[];
  seg.forEach(function(n){var re=/[^\s ]+/g,m;while((m=re.exec(n.nodeValue))){var r=document.createRange();r.setStart(n,m.index);r.setEnd(n,m.index+m[0].length);var rs=r.getClientRects();
    for(var i=0;i<rs.length;i++){if(rs[i].width>0)parts.push({t:m[0],top:rs[i].top,bottom:rs[i].bottom});}}});
  var lines=[],cur=null;
  parts.forEach(function(w){var h=w.bottom-w.top;if(!cur||w.top>=cur.bottom-0.45*h){cur={n:0,bottom:w.bottom,words:[]};lines.push(cur);} cur.n++;cur.words.push(w.t);cur.bottom=Math.max(cur.bottom,w.bottom);});
  return lines;}
function singles(E){var bad=[];segsOf(E).forEach(function(seg){var L=linesOf(seg);if(L.length<2)return;
  L.forEach(function(l,i){if(l.n===1)bad.push({where:i===L.length-1?'last':'mid',word:l.words[0],text:seg.map(function(n){return n.nodeValue;}).join('').replace(/\s+/g,' ').trim().slice(0,90)});});});
  return bad;}

  function isWS(c){return c===' '||c==='\n'||c==='\t'||c==='\r';}
function bind(E,saved){segsOf(E).forEach(function(seg){
  var chars=[];seg.forEach(function(n){var v=n.nodeValue;for(var i=0;i<v.length;i++)chars.push({n:n,i:i,c:v[i]});});
  var e=chars.length-1;while(e>=0&&isWS(chars[e].c))e--;if(e<0)return;          // end of the last word
  var s=e;while(s>=0&&!isWS(chars[s].c))s--;if(s<0)return;                      // space just before the last word
  var g=s;while(g>=0&&isWS(chars[g].c))g--;if(g<0)return;                       // end of the word before it
  var touched=new Map(),k;
  for(k=g+1;k<=s;k++){if(!touched.has(chars[k].n))touched.set(chars[k].n,chars[k].n.nodeValue.split(''));}
  for(k=g+1;k<=s;k++){touched.get(chars[k].n)[chars[k].i]=(k===g+1)?' ':'';}
  var w0=E.getBoundingClientRect().width,d0=document.documentElement.scrollWidth;
  var mine=[];touched.forEach(function(arr,n){mine.push([n,n.nodeValue]);n.nodeValue=arr.join('');});
  // back off if the pair overflows, or if it forced the box (or the page) to grow wider
  if(E.clientWidth>0&&(E.scrollWidth>E.clientWidth+1||Math.abs(E.getBoundingClientRect().width-w0)>0.5||document.documentElement.scrollWidth>d0)){mine.forEach(function(m){m[0].nodeValue=m[1];});}
  else{mine.forEach(function(m){saved.push(m);});}
});}

  function unbind(ad) { (ad.__saved || []).forEach(function (s) { s[0].nodeValue = s[1]; }); ad.__saved = []; }
  function bindAll(ad) { unbind(ad); blocksIn(ad).forEach(function (E) { bind(E, ad.__saved); }); }
  /* For every [data-fit] block: the largest size (stepping down from data-fit) that fits its box and leaves no single-word line. */
  function fit(ad) {
    [].forEach.call(ad.querySelectorAll('[data-fit]'), function (el) {
      var box = el.parentElement, cs = getComputedStyle(box), checkH = el.dataset.fitH !== '0';
      var availH = box.clientHeight - parseFloat(cs.paddingTop) - parseFloat(cs.paddingBottom);
      var max = +el.dataset.fit, min = +el.dataset.min || 40, best = min;
      for (var s = max; s >= min; s -= 2) {
        el.style.fontSize = s + 'px'; bindAll(ad);
        var okW = el.scrollWidth <= el.clientWidth + 1, okH = !checkH || el.scrollHeight <= availH + 1;
        var single = blocksIn(el).some(function (b) { return singles(b).length > 0; });
        if (okW && okH && !single) { best = s; break; }
      }
      el.style.fontSize = best + 'px';
    });
    bindAll(ad);
  }

  /* ---------------------------------------------------------------- wording */
  /* Only italics, line breaks and keep-together spans are allowed in ad text. Everything else is reduced to its text. */
  var DROP = { SCRIPT: 1, STYLE: 1, IFRAME: 1, OBJECT: 1, EMBED: 1, TEMPLATE: 1, NOSCRIPT: 1 };
  function sanitize(html) {
    var t = document.createElement('template'); t.innerHTML = String(html == null ? '' : html);
    var out = document.createElement('div');
    (function walk(src, dst) {
      [].forEach.call(src.childNodes, function (n) {
        if (n.nodeType === 3) { dst.appendChild(document.createTextNode(n.nodeValue)); return; }
        if (n.nodeType !== 1 || DROP[n.tagName]) return;
        var el = null;
        if (n.tagName === 'BR') { dst.appendChild(document.createElement('br')); return; }
        if (n.tagName === 'EM' || n.tagName === 'I') el = document.createElement('em');
        else if (n.tagName === 'SPAN' && n.classList.contains('nw')) { el = document.createElement('span'); el.className = 'nw'; }
        if (el) { walk(n, el); dst.appendChild(el); } else walk(n, dst);
      });
    })(t.content, out);
    return out.innerHTML.replace(/ |&nbsp;/g, ' ').replace(/\s*[—–]\s*/g, ', ').replace(/\s+/g, ' ').trim();
  }
  function plain(s) { var d = document.createElement('div'); d.innerHTML = sanitize(s); return d.textContent.trim(); }
  /* The blocks of an ad a reviewer can change: every text block except the button, the logo row numbers and the guide mock-up. */
  function editable(ad) {
    var bl = blocksIn(ad).filter(function (E) {
      if (E === ad || E.closest('.cta,.mock,.h-guide ul,.gr ul')) return false;
      return !/^[\d=.\s]*$/.test(E.textContent);
    });
    /* a headline whose italic part sits on its own line holds a block inside a block: keep the outer one */
    return bl.filter(function (E) { return !bl.some(function (o) { return o !== E && o.contains(E); }); });
  }
  function role(E) {
    var c = E.classList, tag = E.tagName;
    if (c.contains('qt')) return 'owner question shown as a quote';
    if (c.contains('rh') || tag === 'H1') return 'headline';
    if (c.contains('h')) return 'headline, bold first part';
    if (c.contains('s')) return 'headline, lighter second part';
    if (c.contains('sup') || tag === 'P') return 'supporting line under the headline';
    if (c.contains('r')) return 'statement row';
    if (c.contains('q')) return 'chart row: owner question';
    if (c.contains('a')) return 'chart row: what Boldt delivers';
    if (c.contains('d')) return 'card text';
    if (tag === 'LI') return 'list item';
    if (tag === 'B') return E.closest('.vc,.ch') ? 'column label' : 'card title, very short';
    if (tag === 'SPAN') return E.closest('.ch') ? 'column label' : 'card text';
    return 'text';
  }
  function norm(h) { return String(h).replace(/\s+/g, ' ').trim(); }

  /* ---------------------------------------------------------------- live ads */
  var FONTS = (document.fonts && document.fonts.load ? Promise.all([
    document.fonts.load("400 40px 'Playfair Display'"), document.fonts.load("italic 400 40px 'Playfair Display'"),
    document.fonts.load('400 40px Archivo'), document.fonts.load('800 40px Archivo'), document.fonts.load('italic 400 40px Archivo'),
    document.fonts.load('300 40px Montserrat'), document.fonts.load('700 40px Montserrat'), document.fonts.load('italic 500 40px Montserrat')
  ]).then(function () { return document.fonts.ready; }) : Promise.resolve()).catch(function () {});
  function imagesReady(ad) {
    return Promise.all([].map.call(ad.querySelectorAll('img'), function (i) {
      return i.complete && i.naturalWidth ? null : new Promise(function (r) { i.addEventListener('load', r); i.addEventListener('error', r); });
    }));
  }
  function saved(st) {
    var it = items[st.card.dataset.id] || {}, n = st.blocks.length + st.copy.length;
    return it.edited && Array.isArray(it.edits) && it.base === st.card.dataset.base && it.edits.length === n ? it.edits : null;
  }
  /* The ad's wording right now: image blocks first, then the four LinkedIn fields. */
  function wording(st) { return (saved(st) || st.base.concat(st.copyBase)).slice(); }
  function draw(st) {
    var e = wording(st), n = st.blocks.length;
    unbind(st.ad);
    st.blocks.forEach(function (b, i) { var h = e[i] == null ? '' : sanitize(e[i]); b.innerHTML = h || st.base[i]; });
    st.copy.forEach(function (el, i) { if (el === document.activeElement) return; el.textContent = (e[n + i] != null && typed(e[n + i])) || st.copyBase[i]; });   /* LinkedIn fields are plain text, shown exactly as saved */
    [].forEach.call(st.ad.querySelectorAll('[data-fit]'), function (el) { el.style.fontSize = ''; });
    var tf = st.scaler.style.transform; st.scaler.style.transform = 'none';   /* measure at full size */
    try { fit(st.ad); } finally { st.scaler.style.transform = tf; }
  }
  function rescale(st) { var w = st.shot.clientWidth; if (w) st.scaler.style.transform = 'scale(' + (w / 1200) + ')'; }
  function mount(card) {
    var id = card.dataset.id;
    if (mounted[id]) return mounted[id].ready;
    var st = mounted[id] = { card: card };
    st.ready = FONTS.then(function () {
      if (!CAN_LIVE) throw new Error('This browser cannot draw live ads.');
      var tpl = $('t-' + card.dataset.dir + '-' + card.dataset.ad);
      st.shot = card.querySelector('.shot'); st.live = st.shot.querySelector('.live');
      st.scaler = document.createElement('div'); st.scaler.className = 'scaler';
      st.host = document.createElement('div');
      var root = st.host.attachShadow({ mode: 'open' }), style = document.createElement('style');
      style.textContent = CSS[card.dataset.dir]; root.appendChild(style); root.appendChild(tpl.content.cloneNode(true));
      st.scaler.appendChild(st.host); st.live.appendChild(st.scaler); st.live.hidden = false;
      st.ad = root.querySelector('.ad');
      st.blocks = editable(st.ad); st.base = st.blocks.map(function (b) { return norm(b.innerHTML); });
      st.copy = [].slice.call(card.querySelectorAll('[data-c]')); st.copyBase = st.copy.map(function (el) { return el.textContent; });
      rescale(st);
      new ResizeObserver(function () { if (st.scaler.parentNode === st.live) rescale(st); }).observe(st.shot);
      return imagesReady(st.ad);
    }).then(function () { draw(st); st.shot.classList.add('on'); return st; })
      .catch(function (err) { if (st.live) { st.live.hidden = true; st.live.textContent = ''; } st.failed = true; throw err; });
    return st.ready;
  }

  /* ---------------------------------------------------------------- review state */
  var name = $('rvName');
  try { name.value = localStorage.getItem(NK) || ''; } catch (e) {}
  name.addEventListener('change', function () { try { localStorage.setItem(NK, name.value.trim()); } catch (e) {} });
  function today(full) { return new Date().toLocaleDateString('en-US', full ? { month: 'short', day: 'numeric', year: 'numeric' } : { month: 'short', day: 'numeric' }); }
  function sync(k, t) { var s = $('sync'); s.className = 'sync ' + k; s.textContent = t || (k === 'busy' ? 'Saving…' : k === 'err' ? 'Not saved. Check your connection.' : 'Saved for everyone'); }
  function save(id) {
    sync('busy');
    return fetch(API, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ c: C, op: 'item', id: id, item: items[id] }) })
      .then(function (r) { return r.json(); }).then(function (j) { if (!j.ok) throw 0; sync('ok'); }).catch(function () { sync('err'); });
  }
  function item(id) { return items[id] = items[id] || { status: 'pending' }; }
  function counts() {
    var o = 0, c = 0, r = 0;
    cards.forEach(function (a) { var it = items[a.dataset.id] || {}; if (it.removed) r++; else if (it.status === 'approved') o++; else if (it.status === 'changes') c++; });
    $('cOk').textContent = o; $('cCh').textContent = c; $('cRm').textContent = r; $('cP').textContent = cards.length - o - c - r;
  }
  function paint(a) {
    var it = items[a.dataset.id] || { status: 'pending' }, rv = a.querySelector('.rv');
    rv.dataset.status = it.status || 'pending';
    rv.querySelector('.chip').textContent = it.status === 'approved' ? 'Approved' : it.status === 'changes' ? 'Needs changes' : 'Not reviewed';
    a.querySelector('.ap').setAttribute('aria-pressed', it.status === 'approved'); a.querySelector('.ch').setAttribute('aria-pressed', it.status === 'changes');
    a.classList.toggle('st-approved', it.status === 'approved'); a.classList.toggle('st-changes', it.status === 'changes'); a.classList.toggle('gone', !!it.removed);
    var ta = a.querySelector('.nt textarea'); if (document.activeElement !== ta) ta.value = it.note || '';
    a.querySelector('.who').textContent = it.status && it.status !== 'pending' && it.at ? ((it.status === 'approved' ? 'Approved' : 'Flagged') + (it.by ? ' by ' + it.by : '') + ', ' + it.at) : '';
    var edited = !!(it.edited && it.base === a.dataset.base);
    a.querySelector('.undo').hidden = !edited;
    a.querySelector('.ewho').textContent = edited ? ('Wording edited' + (it.eby ? ' by ' + it.eby : '') + (it.eat ? ', ' + it.eat : '') + (it.req ? ': “' + it.req + '”' : '')) : '';
    counts();
  }

  /* ---------------------------------------------------------------- request an edit */
  function aimsg(a, t, kind) { var m = a.querySelector('.aimsg'); m.textContent = t || ''; m.className = 'aimsg' + (kind ? ' ' + kind : ''); }
  function setWording(st, next, req) {
    var id = st.card.dataset.id, it = item(id), cur = saved(st);
    var hist = (it.base === st.card.dataset.base && Array.isArray(it.hist) ? it.hist : []).slice();
    hist.push({ edits: cur, req: it.req || '', by: it.eby || '', at: it.eat || '' });
    it.hist = hist.slice(-MAX_HIST); it.edits = next; it.edited = true; it.base = st.card.dataset.base;
    it.req = req.slice(0, MAX_REQ); it.eby = name.value.trim(); it.eat = today();
    draw(st); paint(st.card); return save(id);
  }
  function requestEdit(a) {
    var ta = a.querySelector('.ai textarea'), req = ta.value.trim(), go = a.querySelector('.go');
    if (!req) { ta.focus(); return; }
    if (a.dataset.busy) return;
    a.dataset.busy = '1'; go.disabled = true; aimsg(a, 'Updating the wording…');
    mount(a).then(function (st) {
      var w = wording(st), n = st.blocks.length;
      var ad = { label: a.dataset.label, direction: a.dataset.dirname, kind: a.dataset.kind,
        image: st.blocks.map(function (b, i) { return { role: role(b), text: w[i] }; }),
        intro_a: w[n], intro_b: w[n + 1], head_a: w[n + 2], head_b: w[n + 3] };
      return fetch(EDIT, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ c: C, id: a.dataset.id, request: req.slice(0, MAX_REQ), ad: ad }) })
        .then(function (r) { return r.json().catch(function () { return { ok: false }; }); })
        .then(function (j) {
          if (!j.ok || !j.ad || !Array.isArray(j.ad.image) || j.ad.image.length !== n) throw new Error(j.error || '');
          var next = j.ad.image.map(function (h, i) { return sanitize(h) || w[i]; })
            .concat([j.ad.intro_a, j.ad.intro_b, j.ad.head_a, j.ad.head_b].map(function (t, i) { return plain(t) || w[n + i]; }));
          var same = next.every(function (v, i) { return norm(v) === norm(w[i]); });
          if (same) { aimsg(a, j.note || 'Nothing changed. Try describing the edit another way.', 'warn'); return; }
          return setWording(st, next, req).then(function () { ta.value = ''; aimsg(a, j.note || 'Updated.', 'ok'); });
        });
    }).catch(function (err) {
      aimsg(a, (err && err.message) || "That edit couldn't be applied. Try again in a minute.", 'err');
    }).then(function () { delete a.dataset.busy; go.disabled = false; });
  }
  function undo(a) {
    mount(a).then(function (st) {
      var id = a.dataset.id, it = item(id), hist = (Array.isArray(it.hist) ? it.hist : []).slice(), prev = hist.pop();
      if (prev && Array.isArray(prev.edits)) { it.edits = prev.edits; it.edited = true; it.req = prev.req || ''; it.eby = prev.by || ''; it.eat = prev.at || ''; }
      else { delete it.edits; delete it.edited; delete it.req; delete it.eby; delete it.eat; }
      it.hist = hist; if (!it.edited) delete it.hist;
      draw(st); paint(a); aimsg(a, it.edited ? 'Went back one edit.' : 'Back to the original wording.', 'ok');
      return save(id);
    }).catch(function () { aimsg(a, "Undo didn't work. Reload the page and try again.", 'err'); });
  }

  /* ---------------------------------------------------------------- edit the LinkedIn text by hand */
  var LIMITS = { intro: 210, head: 70 };   /* the same lengths the AI is asked to keep */
  function typed(v) { return String(v).replace(/\u00a0/g, ' ').replace(/\s*[\u2014\u2013]\s*/g, ', ').replace(/\s+/g, ' ').trim(); }
  function commitCopy(a, i, t, before, el) {
    mount(a).then(function (st) {
      var w = wording(st), n = st.blocks.length;
      if (norm(w[n + i]) === norm(t)) return;
      var next = w.slice(), label = (i < 2 ? 'intro text ' : 'headline ') + (i % 2 ? 'B' : 'A');
      next[n + i] = t;
      return setWording(st, next, 'Typed a new ' + label).then(function () { aimsg(a, 'Saved your ' + label + '.', 'ok'); });
    }).catch(function () { el.textContent = before; aimsg(a, "That change couldn't be saved. Reload the page and try again.", 'err'); });
  }
  function handEdit(a) {
    [].forEach.call(a.querySelectorAll('[data-c]'), function (el, i) {
      var isHead = /^head/.test(el.dataset.c), limit = isHead ? LIMITS.head : LIMITS.intro, cc = el.parentNode.querySelector('.cc'), before = '';
      el.setAttribute('contenteditable', 'true'); el.setAttribute('spellcheck', 'true'); el.setAttribute('role', 'textbox'); el.setAttribute('tabindex', '0');
      el.setAttribute('aria-label', (isHead ? 'Headline ' : 'Intro text ') + (i % 2 ? 'B' : 'A') + '. Click to edit.');
      function count() { if (!cc) return; var n = typed(el.textContent).length; cc.textContent = n + ' of ' + limit + ' characters'; cc.classList.toggle('over', n > limit); }
      el.addEventListener('focus', function () { before = el.textContent; if (cc) cc.hidden = false; count(); mount(a).catch(function () {}); });
      el.addEventListener('input', count);
      el.addEventListener('keydown', function (e) {
        if (e.key === 'Enter') { e.preventDefault(); el.blur(); }
        else if (e.key === 'Escape') { el.textContent = before; el.blur(); }
      });
      el.addEventListener('paste', function (e) {   /* plain text only */
        e.preventDefault();
        var t = ((e.clipboardData || window.clipboardData).getData('text') || '').replace(/\s+/g, ' '), sel = window.getSelection();
        if (!sel.rangeCount) return;
        var r = sel.getRangeAt(0); r.deleteContents(); r.insertNode(document.createTextNode(t)); r.collapse(false); count();
      });
      el.addEventListener('blur', function () {
        if (cc) cc.hidden = true;
        var t = typed(el.textContent);
        el.textContent = t || before;   /* also drops any formatting the browser added */
        if (t && t !== typed(before)) commitCopy(a, i, t, before, el);
      });
    });
  }

  /* ---------------------------------------------------------------- PNG and ZIP */
  function pngUrl(a) {
    return mount(a).then(function (st) {
      var h = window.htmlToImage;
      if (!h) throw new Error('The export tool did not load. Reload the page and try again.');
      var opt = { width: 1200, height: 1200, canvasWidth: 1200, canvasHeight: 1200, pixelRatio: 1, skipAutoScale: true };
      var run = function () { return h.toPng(st.ad, opt); };
      return SAFARI ? run().then(run) : run();   /* Safari needs a warm-up pass before fonts and photos show */
    });
  }
  function bytes(dataUrl) { var b = atob(dataUrl.split(',')[1]), u = new Uint8Array(b.length); for (var i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u; }
  function saveAs(blobOrUrl, file) {
    var url = typeof blobOrUrl === 'string' ? blobOrUrl : URL.createObjectURL(blobOrUrl), l = document.createElement('a');
    l.href = url; l.download = file; document.body.appendChild(l); l.click(); document.body.removeChild(l);
    if (typeof blobOrUrl !== 'string') setTimeout(function () { URL.revokeObjectURL(url); }, 60000);
  }
  function isEdited(a) { var it = items[a.dataset.id] || {}; return !!(it.edited && it.base === a.dataset.base); }
  var NO_DRAW = "This browser couldn't draw the edited ad. Try Chrome or Edge.";
  function download(a, btn) {
    var label = btn.textContent; btn.textContent = 'Preparing…'; btn.disabled = true;
    pngUrl(a).then(function (url) { saveAs(url, a.dataset.file + '.png'); })
      .catch(function () {   /* the original PNG is only right when the wording hasn't been changed */
        if (isEdited(a)) aimsg(a, NO_DRAW, 'err'); else saveAs(a.dataset.png, a.dataset.file + '.png');
      })
      .then(function () { btn.textContent = label; btn.disabled = false; });
  }
  var CRC = (function () { var t = [], c, n, k; for (n = 0; n < 256; n++) { c = n; for (k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; } return t; })();
  function crc32(u) { var c = 0xFFFFFFFF; for (var i = 0; i < u.length; i++) c = CRC[(c ^ u[i]) & 0xFF] ^ (c >>> 8); return (c ^ 0xFFFFFFFF) >>> 0; }
  /* A plain ZIP (stored, no compression: PNGs are already compressed). files: [{name, data: Uint8Array}] */
  function zip(files) {
    var enc = new TextEncoder(), parts = [], central = [], off = 0, d = new Date();
    var time = ((d.getHours() << 11) | (d.getMinutes() << 5) | (d.getSeconds() >> 1)) & 0xFFFF, date = (((d.getFullYear() - 1980) << 9) | ((d.getMonth() + 1) << 5) | d.getDate()) & 0xFFFF;
    files.forEach(function (f) {
      var nm = enc.encode(f.name), crc = crc32(f.data), sz = f.data.length;
      var lh = new DataView(new ArrayBuffer(30));
      lh.setUint32(0, 0x04034b50, true); lh.setUint16(4, 20, true); lh.setUint16(6, 0x0800, true); lh.setUint16(10, time, true); lh.setUint16(12, date, true);
      lh.setUint32(14, crc, true); lh.setUint32(18, sz, true); lh.setUint32(22, sz, true); lh.setUint16(26, nm.length, true);
      parts.push(new Uint8Array(lh.buffer), nm, f.data);
      var ch = new DataView(new ArrayBuffer(46));
      ch.setUint32(0, 0x02014b50, true); ch.setUint16(4, 20, true); ch.setUint16(6, 20, true); ch.setUint16(8, 0x0800, true); ch.setUint16(12, time, true); ch.setUint16(14, date, true);
      ch.setUint32(16, crc, true); ch.setUint32(20, sz, true); ch.setUint32(24, sz, true); ch.setUint16(28, nm.length, true); ch.setUint32(42, off, true);
      central.push(new Uint8Array(ch.buffer), nm); off += 30 + nm.length + sz;
    });
    var csz = central.reduce(function (s, p) { return s + p.length; }, 0), end = new DataView(new ArrayBuffer(22));
    end.setUint32(0, 0x06054b50, true); end.setUint16(8, files.length, true); end.setUint16(10, files.length, true); end.setUint32(12, csz, true); end.setUint32(16, off, true);
    return new Blob(parts.concat(central, [new Uint8Array(end.buffer)]), { type: 'application/zip' });
  }
  function csvCell(v) { return '"' + String(v == null ? '' : v).replace(/"/g, '""') + '"'; }
  function downloadAll(btn) {
    var list = cards.filter(function (a) { return !(items[a.dataset.id] || {}).removed; });
    if (!list.length || btn.disabled) return;
    var label = btn.textContent, files = [], left = 0, i = 0;
    var rows = [['Ad', 'Direction', 'Kind', 'File', 'On-image text', 'Intro text A', 'Intro text B', 'Headline A', 'Headline B', 'Status', 'Wording edited'].map(csvCell).join(',')];
    btn.disabled = true;
    (function next() {
      if (i >= list.length) {
        files.push({ name: 'Outlook-2027_Ad-Copy.csv', data: new TextEncoder().encode('﻿' + rows.join('\r\n')) });
        saveAs(zip(files), 'Outlook-2027_LinkedIn-Ads_1200x1200.zip');
        btn.textContent = label; btn.disabled = false;
        sync(left ? 'err' : 'ok', left ? (left + ' edited ad' + (left === 1 ? ' was' : 's were') + " left out because this browser couldn't draw " + (left === 1 ? 'it' : 'them') + '. Try Chrome or Edge.') : 'ZIP ready: ' + (files.length - 1) + ' ads');
        return;
      }
      var a = list[i++], folder = a.dataset.dirname + '/' + (a.dataset.kind === 'retargeting' ? 'Retargeting' : 'Awareness') + '/';
      btn.textContent = 'Preparing ' + i + ' of ' + list.length + '…';
      pngUrl(a).then(function (url) { return bytes(url); })
        .catch(function () {   /* an unedited ad can use its original PNG; an edited one can't */
          if (isEdited(a)) throw new Error('edited');
          return fetch(a.dataset.png).then(function (r) { if (!r.ok) throw new Error('missing'); return r.arrayBuffer(); }).then(function (b) { return new Uint8Array(b); });
        })
        .then(function (data) {
          files.push({ name: folder + a.dataset.file + '.png', data: data });
          var st = mounted[a.dataset.id], it = items[a.dataset.id] || {}, w = st && !st.failed && st.blocks ? wording(st) : null, n = w ? st.blocks.length : 0;
          var img = w ? w.slice(0, n).map(plain).join(' | ') : '', cp = w ? w.slice(n) : [].map.call(a.querySelectorAll('[data-c]'), function (el) { return el.textContent; });
          rows.push([a.dataset.label, a.dataset.dirname, a.dataset.kind, a.dataset.file + '.png', img, cp[0], cp[1], cp[2], cp[3],
            it.status === 'approved' ? 'Approved' : it.status === 'changes' ? 'Needs changes' : 'Not reviewed', it.edited && it.base === a.dataset.base ? 'Yes' : 'No'].map(csvCell).join(','));
        })
        .catch(function () { left++; })
        .then(function () { setTimeout(next, 30); });
    })();
  }

  /* ---------------------------------------------------------------- large view */
  var zoom = $('zoom'), zoomed = null;
  function fitZoom() { if (zoomed) zoomed.scaler.style.transform = 'scale(' + (Math.min(innerWidth, innerHeight) * 0.92 / 1200) + ')'; }
  function openZoom(st) { zoomed = st; zoom.querySelector('.zin').appendChild(st.scaler); zoom.hidden = false; fitZoom(); }
  function closeZoom() { if (!zoomed) return; var st = zoomed; zoomed = null; st.live.appendChild(st.scaler); zoom.hidden = true; rescale(st); }
  if (zoom) { zoom.addEventListener('click', closeZoom); addEventListener('resize', fitZoom); addEventListener('keydown', function (e) { if (e.key === 'Escape') closeZoom(); }); }

  /* ---------------------------------------------------------------- wire up */
  cards.forEach(function (a) {
    var id = a.dataset.id, t;
    function set(st) { var x = item(id); x.status = x.status === st ? 'pending' : st; x.by = name.value.trim(); x.at = today(); x.atFull = today(1); paint(a); save(id); }
    a.querySelector('.ap').onclick = function () { set('approved'); };
    a.querySelector('.ch').onclick = function () { set('changes'); var ta = a.querySelector('.nt textarea'); if (!ta.value) ta.focus(); };
    a.querySelector('.rm').onclick = function () {
      var b = this;
      if (!b.classList.contains('armed')) { b.classList.add('armed'); b.textContent = 'Click again to remove'; setTimeout(function () { b.classList.remove('armed'); b.textContent = 'Remove'; }, 3500); return; }
      var x = item(id); x.removed = true; x.by = name.value.trim(); x.at = today(); paint(a); save(id);
    };
    a.querySelector('.nt textarea').addEventListener('input', function () { var x = item(id); x.note = this.value; clearTimeout(t); t = setTimeout(function () { save(id); }, 700); });
    if (CAN_LIVE) handEdit(a);
    a.querySelector('.go').onclick = function () { requestEdit(a); };
    a.querySelector('.ai textarea').addEventListener('keydown', function (e) { if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) { e.preventDefault(); requestEdit(a); } });
    a.querySelector('.undo').onclick = function () { undo(a); };
    a.querySelector('.dl').onclick = function () { download(a, this); };
    a.querySelector('.shot').addEventListener('click', function () {
      var st = mounted[id];
      if (st && !st.failed && st.scaler && zoom) openZoom(st); else window.open(a.dataset.png, '_blank', 'noopener');
    });
    paint(a);
  });
  var all = $('dlAll');
  if (all) all.onclick = function () { downloadAll(all); };
  if (location.hash === '#download' && all) { all.classList.add('pulse'); all.focus(); }

  /* Draw each ad as it comes near the screen. */
  function watch() {
    if (!CAN_LIVE) return;
    var io = 'IntersectionObserver' in window ? new IntersectionObserver(function (es) {
      es.forEach(function (en) { if (en.isIntersecting) { io.unobserve(en.target); mount(en.target).catch(function () {}); } });
    }, { rootMargin: '600px 0px' }) : null;
    cards.forEach(function (a) { if ((items[a.dataset.id] || {}).removed) return; if (io) io.observe(a); else mount(a).catch(function () {}); });
  }
  fetch(API + '?c=' + C, { cache: 'no-store' }).then(function (r) { return r.json(); })
    .then(function (j) { if (!j.ok) throw 0; items = (j.state || {}).items || {}; cards.forEach(paint); })
    .catch(function () { $('sync').textContent = 'Review status is not available right now.'; })
    .then(watch);

  window.__slReview = { mount: mount, mounted: mounted, pngUrl: pngUrl, zip: zip, sanitize: sanitize, items: function () { return items; } };   /* for testing */
})();
