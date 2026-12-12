(function(){
  'use strict';
  var PAGE = 60;
  var data = [], meta = null, filtered = [], shown = 0;
  var state = {heading:'', tag:'', q:'', month:''};
  var headingBySlug = {}, tagBySlug = {};
  var $ = function(id){ return document.getElementById(id); };
  // old tag slugs that still open a renamed tag (keeps earlier share links working)
  var TAG_ALIASES = {'wtf-is-he-talking-about':'incoherent-remarks'};
  var MONTHS = ['January','February','March','April','May','June','July','August','September','October','November','December'];

  function slug(s){ return s.toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,''); }
  function esc(s){ return String(s == null ? '' : s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];}); }
  function fmtDay(iso){
    var p = iso.split('-'), d = new Date(Date.UTC(+p[0], +p[1]-1, +p[2]));
    return d.toLocaleDateString('en-US',{weekday:'long', month:'long', day:'numeric', year:'numeric', timeZone:'UTC'});
  }
  function fmtMonth(ym){ var p = ym.split('-'); return MONTHS[+p[1]-1] + ' ' + p[0]; }

  function readHash(){
    var h = location.hash.replace(/^#/,''), s = {heading:'', tag:'', q:'', month:''};
    h.split('&').forEach(function(kv){
      if(!kv) return;
      var i = kv.indexOf('='); if(i < 0) return;
      var k = kv.slice(0,i), v = decodeURIComponent(kv.slice(i+1).replace(/\+/g,' '));
      if(k in s) s[k] = v;
    });
    if(s.tag){ s.tag = slug(s.tag); if(TAG_ALIASES[s.tag]) s.tag = TAG_ALIASES[s.tag]; }
    return s;
  }
  function writeHash(){
    var parts = [];
    ['heading','tag','month','q'].forEach(function(k){ if(state[k]) parts.push(k + '=' + encodeURIComponent(state[k])); });
    var h = parts.length ? '#' + parts.join('&') : ' ';
    if(history.replaceState) history.replaceState(null, '', parts.length ? h : location.pathname + location.search);
    else location.hash = h;
  }

  function buildControls(){
    var counts = {};
    data.forEach(function(e){ counts[e.heading] = (counts[e.heading]||0) + 1; });
    var wrap = $('headings'), html = '<button class="hbtn" data-h="" aria-pressed="false">All<span class="n">' + data.length.toLocaleString() + '</span></button>';
    meta.headings.forEach(function(h){
      headingBySlug[h.slug] = h.name;
      h.tags.forEach(function(t){ tagBySlug[slug(t)] = t; });
      html += '<button class="hbtn" data-h="' + h.slug + '" aria-pressed="false">' + esc(h.name) + '<span class="n">' + (counts[h.name]||0).toLocaleString() + '</span></button>';
    });
    wrap.innerHTML = html;
    wrap.addEventListener('click', function(ev){
      var b = ev.target.closest('.hbtn'); if(!b) return;
      state.heading = (state.heading === b.dataset.h) ? '' : b.dataset.h;
      state.tag = '';
      apply(true);
    });
    var months = {}, sel = $('month');
    data.forEach(function(e){ months[e.date.slice(0,7)] = (months[e.date.slice(0,7)]||0) + 1; });
    Object.keys(months).sort().reverse().forEach(function(m){
      var o = document.createElement('option'); o.value = m; o.textContent = fmtMonth(m) + ' (' + months[m] + ')'; sel.appendChild(o);
    });
    sel.addEventListener('change', function(){ state.month = sel.value; apply(true); });
    var t;
    $('q').addEventListener('input', function(){
      clearTimeout(t); var v = this.value;
      t = setTimeout(function(){ state.q = v.trim(); apply(true); }, 180);
    });
  }

  function matches(e, words){
    if(state.heading && e._hs !== state.heading) return false;
    if(state.tag && e._ts.indexOf(state.tag) < 0) return false;
    if(state.month && e.date.slice(0,7) !== state.month) return false;
    for(var i=0;i<words.length;i++){ if(e._search.indexOf(words[i]) < 0) return false; }
    return true;
  }

  function highlight(text, words){
    var safe = esc(text);
    if(!words.length) return safe;
    var re = new RegExp('(' + words.map(function(w){ return esc(w).replace(/[.*+?^${}()|[\]\\]/g,'\\$&'); }).join('|') + ')','gi');
    return safe.replace(re,'<mark>$1</mark>');
  }

  var words = [];
  function apply(scrollTop){
    words = state.q.toLowerCase().split(/\s+/).filter(Boolean);
    filtered = data.filter(function(e){ return matches(e, words); });
    shown = 0;
    $('list').innerHTML = '';
    lastDay = null;
    renderMore();
    // controls state
    Array.prototype.forEach.call(document.querySelectorAll('.hbtn'), function(b){
      b.setAttribute('aria-pressed', String(b.dataset.h === state.heading));
    });
    if($('q').value.trim() !== state.q) $('q').value = state.q;
    $('month').value = state.month;
    var act = $('active'), bits = [];
    if(state.heading) bits.push('<span class="pill">' + esc(headingBySlug[state.heading]||state.heading) + '</span>');
    if(state.tag) bits.push('<span class="pill">Tag: ' + esc(tagBySlug[state.tag]||state.tag) + '</span>');
    if(state.month) bits.push('<span class="pill">' + esc(fmtMonth(state.month)) + '</span>');
    if(state.q) bits.push('<span class="pill">“' + esc(state.q) + '”</span>');
    if(bits.length){
      act.innerHTML = bits.join('') + '<button class="linkbtn" id="clear">Clear filters</button><button class="linkbtn" id="copy">Copy link</button>';
      act.hidden = false;
      $('clear').onclick = function(){ state = {heading:'', tag:'', q:'', month:''}; apply(true); };
      $('copy').onclick = copyLink;
    } else { act.hidden = true; act.innerHTML = ''; }
    $('result-count').textContent = filtered.length
      ? 'Showing ' + filtered.length.toLocaleString() + ' ' + (filtered.length === 1 ? 'entry' : 'entries') + ', newest first'
      : '';
    if(!filtered.length) $('list').innerHTML = '<p class="empty">No entries match. Try a different word or clear the filters.</p>';
    writeHash();
    if(scrollTop){ var r = $('results'); if(window.scrollY > r.offsetTop) window.scrollTo(0, r.offsetTop - controlsHeight()); }
  }

  function copyLink(){
    var b = $('copy'), url = location.href;
    var done = function(){ b.textContent = 'Link copied'; setTimeout(function(){ b.textContent = 'Copy link'; }, 1600); };
    if(navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(url).then(done, function(){ prompt('Copy this link:', url); });
    else prompt('Copy this link:', url);
  }

  var lastDay = null, lastDayEl = null;
  function renderMore(){
    var list = $('list'), end = Math.min(shown + PAGE, filtered.length), frag = document.createDocumentFragment();
    for(var i = shown; i < end; i++){
      var e = filtered[i];
      if(e.date !== lastDay){
        lastDay = e.date;
        lastDayEl = document.createElement('section'); lastDayEl.className = 'day';
        lastDayEl.innerHTML = '<h2>' + fmtDay(e.date) + '</h2>';
        frag.appendChild(lastDayEl);
      }
      var art = document.createElement('article'); art.className = 'entry'; art.id = e.id;
      var h = '<p>' + highlight(e.text, words) + '</p>';
      if(e.image && e.image.src){
        var alt = e.image.alt || '';
        h += '<figure class="entry-photo"><img src="' + esc(e.image.src) + '" alt="' + esc(alt) + '" loading="lazy">';
        if(e.image.credit){
          var credit = 'Photo: ' + esc(e.image.credit);
          if(e.image.creditUrl) credit = '<a href="' + esc(e.image.creditUrl) + '" target="_blank" rel="noopener noreferrer">' + credit + '</a>';
          h += '<figcaption>' + credit + '</figcaption>';
        }
        h += '</figure>';
      }
      h += '<div class="meta">';
      h += '<button class="chip h" data-h="' + e._hs + '">' + esc(e.heading) + '</button>';
      e.tags.forEach(function(t, k){ h += '<button class="chip" data-t="' + e._ts[k] + '">' + highlight(t, words) + '</button>'; });
      if(e.sources && e.sources.length){
        e.sources.forEach(function(s){ h += '<a class="src" href="' + esc(s.url) + '" target="_blank" rel="noopener noreferrer">' + esc(s.outlet) + ' ↗</a>'; });
      } else h += '<span class="needed">Source needed</span>';
      art.innerHTML = h + '</div>';
      lastDayEl.appendChild(art);
    }
    list.appendChild(frag);
    shown = end;
    $('more').hidden = shown >= filtered.length;
    $('results').setAttribute('aria-busy','false');
  }

  function controlsHeight(){ var c = document.querySelector('.controls'); return getComputedStyle(c).position === 'sticky' ? c.offsetHeight : 0; }

  function init(json){
    meta = json.meta; data = json.entries;
    // tolerate sources stored as plain URL strings, missing tags, and null fields
    data.forEach(function(e){
      if(!Array.isArray(e.tags)) e.tags = [];
      e.tags = e.tags.filter(function(t){ return typeof t === 'string'; });
      if(typeof e.heading !== 'string') e.heading = e.heading == null ? '' : String(e.heading);
      if(typeof e.text !== 'string') e.text = e.text == null ? '' : String(e.text);
      if(typeof e.date !== 'string') e.date = '';
      if(!Array.isArray(e.sources)) e.sources = [];
      e.sources = e.sources.map(function(s){
        if(typeof s === 'string'){
          var host = s; try { host = new URL(s).hostname.replace(/^www\./,''); } catch(err) {}
          return {url: s, outlet: host};
        }
        if(s && typeof s === 'object') return {url: typeof s.url === 'string' ? s.url : '', outlet: typeof s.outlet === 'string' ? s.outlet : (typeof s.url === 'string' ? s.url : 'Source')};
        return null;
      }).filter(function(s){ return s && s.url; });
    });
    data.forEach(function(e){
      e._hs = slug(e.heading);
      e._ts = e.tags.map(slug);
      e._search = (e.text + ' ' + e.tags.join(' ') + ' ' + e.heading + ' ' + (e.sources||[]).map(function(s){return s.outlet;}).join(' ')).toLowerCase();
    });
    var first = data[data.length-1].date, last = data[0].date;
    var withSrc = data.filter(function(e){ return e.sources && e.sources.length; }).length;
    var days = {}; data.forEach(function(e){ days[e.date] = 1; });
    $('stats').innerHTML = '<b>' + data.length.toLocaleString() + '</b> entries across <b>' + Object.keys(days).length + '</b> days · ' +
      fmtDay(first).replace(/^\w+, /,'') + ' to ' + fmtDay(last).replace(/^\w+, /,'') + ' · Last updated ' + fmtDay(meta.lastUpdated).replace(/^\w+, /,'');
    $('updated').textContent = 'Last updated ' + fmtDay(meta.lastUpdated).replace(/^\w+, /,'') + '. ' + withSrc + ' entries have a linked source so far.';
    buildControls();
    document.documentElement.style.setProperty('--ctrl-h', controlsHeight() + 'px');
    window.addEventListener('resize', function(){ document.documentElement.style.setProperty('--ctrl-h', controlsHeight() + 'px'); });
    $('list').addEventListener('click', function(ev){
      var c = ev.target.closest('.chip'); if(!c) return;
      if(c.dataset.h){ state.heading = c.dataset.h; state.tag = ''; }
      else if(c.dataset.t){ state.tag = c.dataset.t; state.heading = ''; }
      apply(true);
    });
    $('more').addEventListener('click', renderMore);
    if('IntersectionObserver' in window){
      new IntersectionObserver(function(en){ if(en[0].isIntersecting && shown < filtered.length) renderMore(); }, {rootMargin:'800px'}).observe($('sentinel'));
    }
    $('home-link').addEventListener('click', function(ev){ ev.preventDefault(); state = {heading:'', tag:'', q:'', month:''}; apply(false); window.scrollTo(0,0); });
    window.addEventListener('hashchange', function(){ state = readHash(); apply(false); });
    var top = $('top');
    window.addEventListener('scroll', function(){ top.hidden = window.scrollY < 900; }, {passive:true});
    top.addEventListener('click', function(){ window.scrollTo(0,0); });
    state = readHash();
    // accept a heading/tag given by name or slug
    if(state.heading && !headingBySlug[state.heading]) state.heading = slug(state.heading);
    if(state.tag) state.tag = slug(state.tag);
    apply(false);
  }

  fetch('entries.json', {cache:'no-cache'}).then(function(r){ return r.json(); }).then(init).catch(function(){
    $('stats').textContent = 'Sorry, the entries could not be loaded. Please refresh the page.';
  });
})();
