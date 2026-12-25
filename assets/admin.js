(function(){
"use strict";
var $=function(s,c){return (c||document).querySelector(s)};
var $$=function(s,c){return Array.prototype.slice.call((c||document).querySelectorAll(s))};
function esc(s){return String(s==null?"":s).replace(/[&<>"']/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]})}
function get(k,d){try{var v=localStorage.getItem(k);return v?JSON.parse(v):d}catch(e){return d}}
function set(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}}
var form=$("[data-admin-form]"),table=$("[data-admin-table]"),msg=$("[data-admin-msg]");
var published=[],categories=[];
function locals(){return get("mue-admin-articles",[])}
function saveLocals(list){set("mue-admin-articles",list);render()}
function note(t){if(msg)msg.textContent=t}
function slugify(s){return s.toLowerCase().replace(/[^a-z0-9]+/g,"-").replace(/^-+|-+$/g,"")}
function render(){
  var local=locals();
  $("[data-stat-published]").textContent=published.length;
  $("[data-stat-categories]").textContent=categories.length;
  $("[data-stat-local]").textContent=local.length;
  $("[data-stat-newsletter]").textContent=get("mue-newsletter-local",[]).length;
  var rows=local.map(function(a,i){
    return "<tr><td><strong>"+esc(a.title)+"</strong><br><span class='meta'>/articles/"+esc(a.slug)+"/ (local)</span></td>"+
    "<td>"+esc(a.category)+"</td><td>"+esc(a.status||"draft")+(a.featured?" · featured":"")+"</td><td>"+esc(a.trust_label)+"</td>"+
    "<td><button class='btn small ghost' type='button' data-edit='"+i+"'>Edit</button> "+
    "<button class='btn small ghost' type='button' data-del='"+i+"'>Delete</button></td></tr>";
  }).join("");
  rows+=published.map(function(a){
    return "<tr><td><a href='"+a.url+"'><strong>"+esc(a.title)+"</strong></a><br><span class='meta'>"+a.url+"</span></td>"+
    "<td>"+esc(a.categoryName)+"</td><td>Published</td><td>"+esc(a.trust)+"</td>"+
    "<td><a class='btn small ghost' href='"+a.url+"'>View</a> "+
    "<button class='btn small ghost' type='button' data-clone='"+esc(a.slug)+"'>Clone to edit</button></td></tr>";
  }).join("");
  table.innerHTML=rows||"<tr><td colspan='5'>No articles yet.</td></tr>";
  $$("[data-edit]",table).forEach(function(b){b.addEventListener("click",function(){fill(locals()[+b.getAttribute("data-edit")])})});
  $$("[data-del]",table).forEach(function(b){b.addEventListener("click",function(){
    var list=locals(),a=list[+b.getAttribute("data-del")];
    if(window.confirm("Delete local article '"+a.title+"'? This cannot be undone.")){
      list.splice(+b.getAttribute("data-del"),1);saveLocals(list);note("Deleted local article: "+a.title);
    }})});
  $$("[data-clone]",table).forEach(function(b){b.addEventListener("click",function(){
    var a=published.filter(function(x){return x.slug===b.getAttribute("data-clone")})[0];
    if(a)fill({title:a.title,slug:a.slug,category:a.category,trust_label:a.trust,country:a.country,
      era_label:a.era,year:a.year,status:"draft",dek:a.dek,tags:(a.tags||[]).join(", "),
      references:"",seo_title:a.title,seo_description:a.dek});
    note("Cloned published article into the editor as a local draft. Saving will not change the public page.");
  })});
}
function fill(a){
  if(!a)return;
  ["title","slug","category","trust_label","country","era_label","year","status","dek","intro","background",
   "what_happened","remains","conclusion","seo_title","seo_description"].forEach(function(k){
    if(form.elements[k])form.elements[k].value=a[k]==null?"":a[k];
  });
  form.elements.tags.value=Array.isArray(a.tags)?a.tags.join(", "):(a.tags||"");
  form.elements.references.value=Array.isArray(a.references)?a.references.join("\n"):(a.references||"");
  form.elements.featured.checked=!!a.featured;
  updateSeo();
  document.getElementById("editor").scrollIntoView({behavior:"smooth"});
}
function collect(){
  var fd=new FormData(form),o={};
  ["title","slug","category","trust_label","country","era_label","status","dek","intro","background",
   "what_happened","remains","conclusion","seo_title","seo_description"].forEach(function(k){o[k]=String(fd.get(k)||"").trim()});
  o.slug=slugify(o.slug||o.title);
  o.year=parseInt(fd.get("year"),10)||2026;
  o.tags=String(fd.get("tags")||"").split(",").map(function(t){return t.trim()}).filter(Boolean);
  o.references=String(fd.get("references")||"").split("\n").map(function(t){return t.trim()}).filter(Boolean);
  o.featured=!!fd.get("featured");
  o.updated=new Date().toISOString();
  return o;
}
function updateSeo(){
  var t=form.elements.seo_title.value||form.elements.title.value||"Your SEO title";
  var d=form.elements.seo_description.value||form.elements.dek.value||"Your meta description will appear here.";
  var slug=slugify(form.elements.slug.value||form.elements.title.value||"your-slug");
  $("[data-serp-title]").textContent=t;
  $("[data-serp-desc]").textContent=d;
  $("[data-serp-url]").textContent="mysteries-unexplained-events.vercel.app/articles/"+slug+"/";
  $("[data-seo-title-count]").textContent=(form.elements.seo_title.value||"").length;
  $("[data-seo-desc-count]").textContent=(form.elements.seo_description.value||"").length;
}
["title","slug","seo_title","seo_description","dek"].forEach(function(k){
  form.elements[k].addEventListener("input",function(){
    if(k==="title"&&!form.elements.slug.value)form.elements.slug.value=slugify(form.elements.title.value);
    updateSeo();
  });
});
form.addEventListener("submit",function(e){
  e.preventDefault();
  var a=collect();
  if(!a.title||!a.slug){note("Title and slug are required.");return}
  var list=locals(),i=list.findIndex(function(x){return x.slug===a.slug});
  if(i>-1)list[i]=a;else list.unshift(a);
  saveLocals(list);
  note("Saved locally: "+a.title+" ("+a.status+"). Public publishing needs the server CMS, see docs/SETUP.md.");
});
$("[data-new-article]").addEventListener("click",function(){form.reset();updateSeo();document.getElementById("editor").scrollIntoView({behavior:"smooth"})});
$("[data-clear]").addEventListener("click",function(){form.reset();updateSeo();note("Form cleared.")});
$("[data-preview]").addEventListener("click",function(){
  var a=collect(),panel=$("[data-preview-panel]");
  $("[data-preview-body]").innerHTML="<span class='chip'>"+esc(a.category)+"</span> <span class='chip trust'>"+esc(a.trust_label)+"</span>"+
   "<h2 style='margin-top:14px'>"+esc(a.title||"Untitled")+"</h2><p class='lede'>"+esc(a.dek)+"</p>"+
   "<p class='meta'>"+esc(a.country)+" · "+esc(a.era_label)+" · Status: "+esc(a.status)+" (local preview only)</p>"+
   "<div class='article-body'><p class='intro'>"+esc(a.intro)+"</p><h2>Background</h2><p>"+esc(a.background)+"</p>"+
   "<h2>What Happened</h2><p>"+esc(a.what_happened)+"</p><h2>What Remains Unexplained</h2><p>"+esc(a.remains)+"</p>"+
   "<h2>Conclusion</h2><p>"+esc(a.conclusion)+"</p>"+
   (a.references.length?"<h2>References</h2><ul>"+a.references.map(function(r){return "<li>"+esc(r)+"</li>"}).join("")+"</ul>":"")+"</div>";
  panel.hidden=false;panel.scrollIntoView({behavior:"smooth"});
});
$("[data-export]").addEventListener("click",function(){
  var blob=new Blob([JSON.stringify(locals(),null,2)],{type:"application/json"});
  var a=document.createElement("a");a.href=URL.createObjectURL(blob);
  a.download="mysteries-local-articles.json";a.click();URL.revokeObjectURL(a.href);
  note("Exported "+locals().length+" local articles as JSON.");
});
$("[data-import]").addEventListener("change",function(e){
  var file=e.target.files[0];if(!file)return;
  file.text().then(function(text){
    try{
      var data=JSON.parse(text);
      if(!Array.isArray(data))throw new Error("Expected a JSON array");
      var list=locals(),added=0;
      data.forEach(function(a){
        if(a&&a.title&&a.slug&&!list.some(function(x){return x.slug===a.slug})){list.unshift(a);added++}
      });
      saveLocals(list);note("Imported "+added+" new local articles. Duplicates by slug were skipped.");
    }catch(err){note("Import failed: "+err.message)}
  });
});
var adsToggle=$("[data-ads-toggle]");
var settings=get("mue-site-settings",{ads:true});
adsToggle.checked=settings.ads!==false;
adsToggle.addEventListener("change",function(){
  settings.ads=adsToggle.checked;set("mue-site-settings",settings);
  note("Advertisement spaces "+(settings.ads?"shown":"hidden")+" on public pages on this device.");
});
fetch("/assets/search-index.json").then(function(r){return r.json()}).then(function(data){
  published=data.articles;categories=data.categories;
  $("[data-category-select]").innerHTML=categories.map(function(c){
    return "<option value='"+esc(c.slug)+"'>"+esc(c.name)+"</option>"}).join("");
  render();updateSeo();
}).catch(function(){note("Could not load the published library index.");render()});
})();
