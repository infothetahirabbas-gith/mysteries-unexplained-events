(function(){
"use strict";
var $=function(s,c){return (c||document).querySelector(s)};
var $$=function(s,c){return Array.prototype.slice.call((c||document).querySelectorAll(s))};
var store={
  get:function(k,d){try{var v=localStorage.getItem(k);return v?JSON.parse(v):d}catch(e){return d}},
  set:function(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}}
};

/* Theme */
var theme=store.get("mue-theme","dark");
if(theme==="light")document.documentElement.setAttribute("data-theme","light");
$$("[data-theme-toggle]").forEach(function(b){
  b.addEventListener("click",function(){
    var cur=document.documentElement.getAttribute("data-theme")==="light"?"dark":"light";
    if(cur==="light")document.documentElement.setAttribute("data-theme","light");
    else document.documentElement.removeAttribute("data-theme");
    store.set("mue-theme",cur);
    b.setAttribute("aria-label","Switch to "+(cur==="light"?"dark":"light")+" reading mode");
  });
});

/* Mega menu keyboard + click */
$$(".drop").forEach(function(drop){
  var btn=$("button",drop);
  if(!btn)return;
  btn.addEventListener("click",function(e){
    e.stopPropagation();
    var open=drop.classList.contains("open");
    $$(".drop.open").forEach(function(d){d.classList.remove("open")});
    drop.classList.toggle("open",!open);
    btn.setAttribute("aria-expanded",String(!open));
  });
  drop.addEventListener("keydown",function(e){
    if(e.key==="Escape"){drop.classList.remove("open");btn.setAttribute("aria-expanded","false");btn.focus()}
  });
});
document.addEventListener("click",function(){$$(".drop.open").forEach(function(d){d.classList.remove("open")})});

/* Mobile menu */
var burger=$("[data-burger]"),menu=$("[data-mobile-menu]"),scrim=$("[data-scrim]");
function setMenu(open){
  if(!menu)return;
  menu.classList.toggle("open",open);
  if(scrim)scrim.classList.toggle("on",open);
  if(burger)burger.setAttribute("aria-expanded",String(open));
  document.body.style.overflow=open?"hidden":"";
}
if(burger)burger.addEventListener("click",function(){setMenu(!menu.classList.contains("open"))});
if(scrim)scrim.addEventListener("click",function(){setMenu(false)});
$$("[data-menu-close]").forEach(function(b){b.addEventListener("click",function(){setMenu(false)})});
document.addEventListener("keydown",function(e){if(e.key==="Escape")setMenu(false)});

/* Reveal on scroll */
var reduced=window.matchMedia("(prefers-reduced-motion: reduce)").matches;
if("IntersectionObserver" in window&&!reduced){
  var io=new IntersectionObserver(function(entries){
    entries.forEach(function(en){if(en.isIntersecting){en.target.classList.add("in");io.unobserve(en.target)}});
  },{threshold:.08});
  $$(".reveal").forEach(function(el){io.observe(el)});
}else{$$(".reveal").forEach(function(el){el.classList.add("in")})}

/* Animated counters */
$$("[data-count]").forEach(function(el){
  var target=parseInt(el.getAttribute("data-count"),10)||0;
  if(reduced){el.textContent=target;return}
  var started=false;
  var run=function(){
    if(started)return;started=true;
    var t0=null;
    var step=function(ts){
      if(!t0)t0=ts;
      var p=Math.min((ts-t0)/1100,1);
      el.textContent=Math.round(target*(1-Math.pow(1-p,3)));
      if(p<1)requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  };
  if("IntersectionObserver" in window){
    var cio=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){run();cio.disconnect()}})});
    cio.observe(el);
  }else run();
});

/* Reading progress + back to top + TOC active */
var bar=$("[data-progress]"),toTop=$("[data-to-top]");
window.addEventListener("scroll",function(){
  var h=document.documentElement;
  var max=h.scrollHeight-h.clientHeight;
  if(bar)bar.style.width=(max>0?(h.scrollTop/max)*100:0)+"%";
  if(toTop)toTop.classList.toggle("on",h.scrollTop>700);
},{passive:true});
if(toTop)toTop.addEventListener("click",function(){window.scrollTo({top:0,behavior:reduced?"auto":"smooth"})});
var tocLinks=$$(".toc a[href^='#']");
if(tocLinks.length&&"IntersectionObserver" in window){
  var heads=tocLinks.map(function(a){return document.getElementById(a.getAttribute("href").slice(1))}).filter(Boolean);
  var tio=new IntersectionObserver(function(es){
    es.forEach(function(e){
      if(e.isIntersecting){
        tocLinks.forEach(function(a){a.classList.toggle("active",a.getAttribute("href")==="#"+e.target.id)});
      }
    });
  },{rootMargin:"-20% 0px -70% 0px"});
  heads.forEach(function(h){tio.observe(h)});
}

/* Newsletter: honest local-only storage */
$$("[data-newsletter]").forEach(function(form){
  form.addEventListener("submit",function(e){
    e.preventDefault();
    var input=$("input[type=email]",form),msg=$(".form-msg",form.parentElement)||$("[data-news-msg]",form);
    var val=(input.value||"").trim();
    var valid=/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(val);
    if(!valid){
      if(msg){msg.textContent="Please enter a valid email address.";msg.className="form-msg err"}
      input.focus();return;
    }
    var list=store.get("mue-newsletter-local",[]);
    if(list.indexOf(val.toLowerCase())===-1)list.push(val.toLowerCase());
    store.set("mue-newsletter-local",list);
    if(msg){msg.textContent="Saved on this device. Email delivery is not connected yet, so no messages will be sent until a real provider is added.";msg.className="form-msg ok"}
    form.reset();
  });
});

/* Cookie consent: stored choice, analytics only with real IDs after consent */
var consent=store.get("mue-cookie-consent",null);
var cookie=$("[data-cookie]");
if(cookie&&!consent)cookie.classList.add("on");
$$("[data-cookie-choice]").forEach(function(b){
  b.addEventListener("click",function(){
    store.set("mue-cookie-consent",b.getAttribute("data-cookie-choice"));
    if(cookie)cookie.classList.remove("on");
  });
});

/* Ad slots: local setting from editorial studio */
var settings=store.get("mue-site-settings",{ads:true});
if(settings.ads===false)$$(".ad-slot").forEach(function(a){a.hidden=true});

/* Load more grids */
$$("[data-load-more]").forEach(function(btn){
  var grid=document.getElementById(btn.getAttribute("data-load-more"));
  if(!grid)return;
  var step=parseInt(btn.getAttribute("data-step"),10)||6;
  var items=$$("[data-more-item]",grid);
  var shown=step;
  function render(){
    items.forEach(function(it,i){it.style.display=i<shown?"":"none"});
    btn.style.display=shown>=items.length?"none":"";
    var left=items.length-shown;
    if(left>0)btn.textContent="Load more stories ("+left+" remaining)";
  }
  btn.addEventListener("click",function(){shown+=step;render()});
  render();
});

/* Bookmarks */
function bookmarks(){return store.get("mue-bookmarks",[])}
$$("[data-bookmark]").forEach(function(btn){
  var slug=btn.getAttribute("data-bookmark");
  var paint=function(){
    var on=bookmarks().indexOf(slug)>-1;
    btn.classList.toggle("on",on);
    btn.textContent=on?"Bookmarked":"Bookmark";
    btn.setAttribute("aria-pressed",String(on));
  };
  btn.addEventListener("click",function(){
    var list=bookmarks(),i=list.indexOf(slug);
    if(i>-1)list.splice(i,1);else list.push(slug);
    store.set("mue-bookmarks",list);paint();
  });
  paint();
});

/* Share + copy link */
$$("[data-copy-link]").forEach(function(btn){
  btn.addEventListener("click",function(){
    var url=window.location.href;
    var done=function(){btn.textContent="Link copied";setTimeout(function(){btn.textContent="Copy link"},2200)};
    if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(url).then(done,function(){window.prompt("Copy this link",url)});
    else window.prompt("Copy this link",url);
  });
});
$$("[data-share]").forEach(function(btn){
  btn.addEventListener("click",function(){
    var data={title:document.title,url:window.location.href};
    if(navigator.share)navigator.share(data).catch(function(){});
    else if(navigator.clipboard)navigator.clipboard.writeText(data.url);
  });
});

/* Feedback */
$$("[data-feedback]").forEach(function(wrap){
  var slug=wrap.getAttribute("data-feedback");
  var saved=store.get("mue-feedback",{});
  $$("button",wrap).forEach(function(btn){
    if(saved[slug]===btn.getAttribute("data-value"))btn.classList.add("on");
    btn.addEventListener("click",function(){
      saved[slug]=btn.getAttribute("data-value");
      store.set("mue-feedback",saved);
      $$("button",wrap).forEach(function(b){b.classList.toggle("on",b===btn)});
      var note=$("[data-feedback-note]",wrap);
      if(note)note.textContent="Thanks. Your feedback is saved on this device.";
    });
  });
});

/* Search index powered tools */
var indexPromise=null;
function loadIndex(){
  if(!indexPromise)indexPromise=fetch("/assets/search-index.json").then(function(r){return r.json()});
  return indexPromise;
}
function esc(s){return String(s).replace(/[&<>"']/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]})}
function highlight(text,q){
  var t=esc(text);
  q.split(/\s+/).filter(Boolean).forEach(function(w){
    var re=new RegExp("("+w.replace(/[.*+?^${}()|[\]\\]/g,"\\$&")+")","ig");
    t=t.replace(re,"<mark>$1</mark>");
  });
  return t;
}
function cardHTML(a,q){
  return '<article class="card"><a class="thumb" href="'+a.url+'"><img src="'+a.image+'" alt="'+esc(a.alt)+'" loading="lazy" width="640" height="400"></a>'+
  '<div class="pad"><div><span class="chip">'+esc(a.categoryName)+'</span></div>'+
  '<h3><a href="'+a.url+'">'+highlight(a.title,q||"")+'</a></h3><p>'+highlight(a.dek,q||"")+'</p>'+
  '<div class="foot"><span class="meta">'+a.reading+' min read</span><a class="read-link" href="'+a.url+'">Read investigation</a></div></div></article>';
}
function score(a,q){
  q=q.toLowerCase();var s=0;
  if(a.title.toLowerCase().indexOf(q)>-1)s+=10;
  if(a.categoryName.toLowerCase().indexOf(q)>-1)s+=5;
  if((a.tags||[]).join(" ").toLowerCase().indexOf(q)>-1)s+=4;
  if(a.dek.toLowerCase().indexOf(q)>-1)s+=2;
  if((a.text||"").toLowerCase().indexOf(q)>-1)s+=1;
  q.split(/\s+/).forEach(function(w){if(w&&a.title.toLowerCase().indexOf(w)>-1)s+=2});
  return s;
}

/* Search page */
var searchRoot=$("[data-search-page]");
if(searchRoot){
  var input=$("[data-search-input]",searchRoot),catSel=$("[data-search-category]",searchRoot),
      results=$("[data-search-results]",searchRoot),status=$("[data-search-status]",searchRoot),
      suggest=$("[data-suggest-list]",searchRoot),recentWrap=$("[data-recent-searches]",searchRoot);
  var params=new URLSearchParams(window.location.search);
  if(params.get("q"))input.value=params.get("q");
  if(params.get("category")&&catSel)catSel.value=params.get("category");
  function renderRecent(){
    var rec=store.get("mue-recent-searches",[]);
    if(!recentWrap)return;
    recentWrap.innerHTML=rec.length?("<strong>Recent searches:</strong> "+rec.map(function(r){
      return '<button type="button" class="chip trust" data-recent="'+esc(r)+'">'+esc(r)+"</button>";
    }).join(" ")):"";
    $$("[data-recent]",recentWrap).forEach(function(b){
      b.addEventListener("click",function(){input.value=b.getAttribute("data-recent");run(true)});
    });
  }
  function run(save){
    var q=input.value.trim(),cat=catSel?catSel.value:"";
    loadIndex().then(function(data){
      var list=data.articles.filter(function(a){return !cat||a.category===cat||(a.secondary||[]).indexOf(cat)>-1});
      if(q){
        list=list.map(function(a){return{a:a,s:score(a,q)}}).filter(function(x){return x.s>0})
          .sort(function(x,y){return y.s-x.s}).map(function(x){return x.a});
        if(save){
          var rec=store.get("mue-recent-searches",[]).filter(function(r){return r.toLowerCase()!==q.toLowerCase()});
          rec.unshift(q);store.set("mue-recent-searches",rec.slice(0,6));renderRecent();
        }
      }
      status.textContent=list.length?list.length+" result"+(list.length===1?"":"s")+(q?' for "'+q+'"':""):"";
      if(!list.length){
        results.innerHTML='<div class="empty-state"><h3>No matches found</h3><p>Try a shorter search, or explore a category hub instead.</p><p><a class="btn small" href="/mysteries/">Explore all 20 categories</a></p></div>';
      }else{
        results.innerHTML='<div class="grid g3">'+list.map(function(a){return cardHTML(a,q)}).join("")+"</div>";
      }
    });
  }
  var debounce=null;
  input.addEventListener("input",function(){
    clearTimeout(debounce);
    var q=input.value.trim();
    if(q.length>1){
      loadIndex().then(function(data){
        var hits=data.articles.filter(function(a){return score(a,q)>2}).slice(0,6);
        suggest.innerHTML=hits.map(function(a){
          return '<button type="button" data-suggest="'+esc(a.title)+'">'+highlight(a.title,q)+' <span class="meta">'+esc(a.categoryName)+"</span></button>";
        }).join("");
        suggest.style.display=hits.length?"":"none";
        $$("[data-suggest]",suggest).forEach(function(b){
          b.addEventListener("click",function(){input.value=b.getAttribute("data-suggest");suggest.style.display="none";run(true)});
        });
      });
    }else suggest.style.display="none";
    debounce=setTimeout(function(){run(false)},220);
  });
  input.addEventListener("keydown",function(e){if(e.key==="Enter"){e.preventDefault();suggest.style.display="none";run(true)}});
  if(catSel)catSel.addEventListener("change",function(){run(false)});
  document.addEventListener("click",function(e){if(!searchRoot.contains(e.target))suggest.style.display="none"});
  renderRecent();run(false);
}

/* Articles index filter */
var filterRoot=$("[data-article-filter]");
if(filterRoot){
  var fInput=$("[data-filter-input]",filterRoot),fCat=$("[data-filter-category]",filterRoot),
      fTrust=$("[data-filter-trust]",filterRoot),fGrid=$("[data-filter-grid]",filterRoot),
      fStatus=$("[data-filter-status]",filterRoot);
  function frun(){
    var q=fInput.value.trim().toLowerCase(),cat=fCat.value,trust=fTrust.value;
    loadIndex().then(function(data){
      var list=data.articles.filter(function(a){
        return(!cat||a.category===cat||(a.secondary||[]).indexOf(cat)>-1)&&
               (!trust||a.trust===trust)&&
               (!q||(a.title+" "+a.dek+" "+(a.tags||[]).join(" ")).toLowerCase().indexOf(q)>-1);
      });
      fStatus.textContent=list.length+" of "+data.articles.length+" investigations";
      fGrid.innerHTML=list.length?list.map(function(a){return cardHTML(a,q)}).join(""):
        '<div class="empty-state"><h3>No investigations match those filters</h3><p>Clear a filter or try another category.</p></div>';
    });
  }
  [fInput,fCat,fTrust].forEach(function(el){el.addEventListener("input",frun);el.addEventListener("change",frun)});
  frun();
}

/* Country explorer (homepage + discover) */
$$("[data-country-explorer]").forEach(function(root){
  var chips=$("[data-country-chips]",root),out=$("[data-country-results]",root);
  loadIndex().then(function(data){
    var countries={};
    data.articles.forEach(function(a){(countries[a.country]=countries[a.country]||[]).push(a)});
    var names=Object.keys(countries).sort(function(x,y){return countries[y].length-countries[x].length||x.localeCompare(y)});
    chips.innerHTML=names.map(function(n,i){
      return '<button type="button" data-country="'+esc(n)+'" class="'+(i===0?"on":"")+'">'+esc(n)+" ("+countries[n].length+")</button>";
    }).join("");
    function show(name){
      $$("[data-country]",chips).forEach(function(b){b.classList.toggle("on",b.getAttribute("data-country")===name)});
      out.innerHTML=countries[name].map(function(a){
        return '<div class="list-row"><a href="'+a.url+'"><img src="'+a.image+'" alt="'+esc(a.alt)+'" loading="lazy" width="220" height="156"></a><div><span class="chip">'+esc(a.categoryName)+'</span><h3><a href="'+a.url+'">'+esc(a.title)+'</a></h3><p>'+esc(a.dek)+"</p></div></div>";
      }).join("");
    }
    $$("[data-country]",chips).forEach(function(b){b.addEventListener("click",function(){show(b.getAttribute("data-country"))})});
    if(names.length)show(names[0]);
  });
});

/* Mystery timeline tool */
var timelineRoot=$("[data-timeline-tool]");
if(timelineRoot){
  var range=$("[data-timeline-range]",timelineRoot),label=$("[data-timeline-label]",timelineRoot),tout=$("[data-timeline-results]",timelineRoot);
  loadIndex().then(function(data){
    var years=data.articles.map(function(a){return a.year});
    var min=Math.min.apply(null,years),max=Math.max.apply(null,years);
    range.min=min;range.max=max;range.value=max;
    function fmt(y){return y<0?Math.abs(y)+" BCE":String(y)}
    function show(){
      var upto=parseInt(range.value,10);
      label.textContent="Showing investigations dated up to "+fmt(upto);
      var list=data.articles.filter(function(a){return a.year<=upto}).sort(function(x,y){return x.year-y.year});
      tout.innerHTML=list.slice(-14).map(function(a){
        return '<div class="list-row"><a href="'+a.url+'"><img src="'+a.image+'" alt="'+esc(a.alt)+'" loading="lazy" width="220" height="156"></a><div><span class="chip">'+esc(a.era)+'</span><h3><a href="'+a.url+'">'+esc(a.title)+'</a></h3><p>'+esc(a.country)+" · "+esc(a.categoryName)+"</p></div></div>";
      }).join("")||'<p class="meta">No investigations in that range yet.</p>';
    }
    range.addEventListener("input",show);show();
  });
}

/* Evidence vs theory comparison */
var compareRoot=$("[data-compare-tool]");
if(compareRoot){
  var sel=$("[data-compare-select]",compareRoot),cout=$("[data-compare-results]",compareRoot);
  loadIndex().then(function(data){
    sel.innerHTML=data.articles.map(function(a){return '<option value="'+a.slug+'">'+esc(a.title)+"</option>"}).join("");
    function show(){
      var a=data.articles.filter(function(x){return x.slug===sel.value})[0];
      if(!a)return;
      cout.innerHTML='<div class="compare"><div class="col fact"><h3>Documented evidence</h3><ul>'+
        a.evidence.map(function(e){return "<li><strong>"+esc(e.label)+":</strong> "+esc(e.text)+"</li>"}).join("")+
        '</ul></div><div class="col theory"><h3>Leading explanations</h3><ul>'+
        a.explanations.map(function(e){return "<li><strong>"+esc(e.title)+":</strong> "+esc(e.assessment)+"</li>"}).join("")+
        '</ul></div></div><p style="margin-top:16px"><a class="btn small" href="'+a.url+'">Read the full investigation</a></p>';
    }
    sel.addEventListener("change",show);show();
  });
}

/* Related explorer */
var relatedRoot=$("[data-related-tool]");
if(relatedRoot){
  var rsel=$("[data-related-select]",relatedRoot),rout=$("[data-related-results]",relatedRoot);
  loadIndex().then(function(data){
    rsel.innerHTML=data.articles.map(function(a){return '<option value="'+a.slug+'">'+esc(a.title)+"</option>"}).join("");
    function show(){
      var a=data.articles.filter(function(x){return x.slug===rsel.value})[0];
      var rel=data.articles.filter(function(x){
        return x.slug!==a.slug&&(x.category===a.category||(a.secondary||[]).indexOf(x.category)>-1||(x.secondary||[]).indexOf(a.category)>-1||x.country===a.country);
      }).slice(0,6);
      rout.innerHTML='<div class="grid g3">'+rel.map(function(x){return cardHTML(x,"")}).join("")+"</div>";
    }
    rsel.addEventListener("change",show);show();
  });
}

/* Saved bookmarks page */
var savedRoot=$("[data-saved-page]");
if(savedRoot){
  loadIndex().then(function(data){
    var list=bookmarks();
    var mine=data.articles.filter(function(a){return list.indexOf(a.slug)>-1});
    savedRoot.innerHTML=mine.length?'<div class="grid g3">'+mine.map(function(a){return cardHTML(a,"")}).join("")+"</div>":
      '<div class="empty-state"><h3>No bookmarks yet</h3><p>Use the Bookmark button on any investigation and it will appear here, saved on this device.</p><p><a class="btn small" href="/articles/">Browse investigations</a></p></div>';
  });
}

/* World-class upgrade 2027-01-03: Ctrl/Cmd+K command search + recently visited (local only) */
(function(){
  var path=window.location.pathname;
  var recent=store.get("mysteries-recent",[]);
  if(path!=="/"&&path.indexOf("/admin")!==0&&path.indexOf("/search")!==0){
    recent=[{path:path,title:document.title.split("|")[0].trim()}].concat(recent.filter(function(r){return r.path!==path})).slice(0,6);
    store.set("mysteries-recent",recent);
  }
  var overlay=document.createElement("div");
  overlay.className="cmdk";overlay.hidden=true;
  overlay.setAttribute("role","dialog");overlay.setAttribute("aria-modal","true");overlay.setAttribute("aria-label","Command search");
  overlay.innerHTML='<div class="cmdk-box"><label class="sr-only" for="cmdk-input">Search investigations</label>'+
    '<input id="cmdk-input" type="search" placeholder="Search investigations, places, topics..." autocomplete="off">'+
    '<div data-cmdk-results></div><p class="cmdk-note">Esc to close. Recently visited is stored only in your browser.</p></div>';
  document.body.appendChild(overlay);
  var input=overlay.querySelector("input"),out=overlay.querySelector("[data-cmdk-results]"),index=null;
  function renderRecent(){
    out.innerHTML=recent.length?recent.map(function(r){return '<a href="'+esc(r.path)+'"><b>'+esc(r.title)+'</b><span>Recently visited</span></a>'}).join(""):"";
  }
  function open(){overlay.hidden=false;input.value="";renderRecent();input.focus();
    if(!index)loadIndex().then(function(d){index=d});}
  function close(){overlay.hidden=true}
  overlay.addEventListener("click",function(e){if(e.target===overlay)close()});
  document.addEventListener("keydown",function(e){
    if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==="k"){e.preventDefault();overlay.hidden?open():close()}
    if(e.key==="Escape")close();
  });
  input.addEventListener("input",function(){
    var q=input.value.trim().toLowerCase();
    if(q.length<2){renderRecent();return}
    if(!index){out.innerHTML='<p class="cmdk-note">Loading search index...</p>';return}
    var hits=index.articles.filter(function(a){
      return (a.title+" "+a.dek+" "+a.categoryName+" "+(a.tags||[]).join(" ")).toLowerCase().indexOf(q)>-1;
    }).slice(0,8);
    out.innerHTML=hits.length?hits.map(function(a){
      return '<a href="'+esc(a.url)+'"><b>'+esc(a.title)+'</b><span>'+esc(a.categoryName)+" · "+esc(a.dek.slice(0,110))+"</span></a>";
    }).join(""):'<p class="cmdk-note">No matches. Try a shorter term, or open the <a href="/search/" style="display:inline;padding:0;border:0;color:var(--gold);text-decoration:underline">full search page</a>.</p>';
  });
})();
})();
