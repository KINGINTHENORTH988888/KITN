const chapters=[
 {kicker:"CHAPITRE 01 — LES ORIGINES",title:"Le Maroc<br><em>en mouvement.</em>",description:"Des reliefs de l’Atlas aux horizons atlantiques, comprendre un territoire, ses forces et ses transformations.",ar:{kicker:"الفصل 01 — الجذور",title:"المغرب<br><em>في تحول.</em>",description:"من قمم الأطلس إلى آفاق المحيط الأطلسي، اكتشف مجالاً تتقاطع فيه القوى والتحولات.",caption:"الأطلس الكبير · المغرب"},caption:"HAUT ATLAS · MAROC",image:"https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?auto=format&fit=crop&w=2400&q=90",alt:"Massif montagneux"},
 {kicker:"CHAPITRE 02 — LES VILLES",title:"Des villes<br><em>qui racontent.</em>",description:"Des médinas historiques aux métropoles contemporaines, les villes révèlent les rythmes et les ambitions du pays.",ar:{kicker:"الفصل 02 — المدن",title:"مدن<br><em>تحكي الحكايات.</em>",description:"من المدن العتيقة إلى الحواضر المعاصرة، تكشف المدن إيقاع البلاد وطموحاتها.",caption:"ذاكرة المدن · المغرب"},caption:"MÉMOIRES URBAINES · MAROC",image:"https://images.unsplash.com/photo-1539020140153-e479b8c22e70?auto=format&fit=crop&w=2400&q=90",alt:"Architecture marocaine"},
 {kicker:"CHAPITRE 03 — LES HORIZONS",title:"L’espace<br><em>des possibles.</em>",description:"Déserts, montagnes et littoraux dessinent des territoires aux ressources, aux défis et aux potentiels multiples.",ar:{kicker:"الفصل 03 — الآفاق",title:"مجالات<br><em>الاحتمالات.</em>",description:"ترسم الصحارى والجبال والسواحل مجالات متعددة الموارد والتحديات والفرص.",caption:"آفاق واسعة · المغرب"},caption:"GRANDS HORIZONS · MAROC",image:"https://images.unsplash.com/photo-1509316785289-025f5b846b35?auto=format&fit=crop&w=2400&q=90",alt:"Paysage désertique"},
 {kicker:"CHAPITRE 04 — LES TRANSFORMATIONS",title:"Comprendre<br><em>ce qui vient.</em>",description:"Institutions, économie, société et recherche : lire les mutations pour mieux saisir le Maroc de demain.",ar:{kicker:"الفصل 04 — التحولات",title:"افهم<br><em>ما القادم.</em>",description:"المؤسسات والاقتصاد والمجتمع والبحث: قراءة التحولات لفهم مغرب الغد.",caption:"التحولات · المغرب"},caption:"TRANSFORMATIONS · MAROC",image:"https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?auto=format&fit=crop&w=2400&q=90",alt:"Paysage marocain"}
];
const translations={
 ar:{
 edition:"المغرب من زوايا متعددة",navTerritories:"المجالات",navObservatory:"المرصد",navThemes:"القضايا الكبرى",navJournal:"المجلة",explore:"اكتشف KITN",heroKicker:"بلد واحد. آفاق متعددة.",discover:"اكتشف المغرب",scroll:"مرر لاكتشاف المزيد",manifestoLabel:"المجال",manifestoOverline:"ملتقى العوالم",manifestoTitle:"لا تختزل حدودُه حكايةَ وطن.",manifestoText:"تُروى حكاية الوطن من خلال مناظره ومدنه ومؤسساته وموارده ومسارات من يصنعون تحوّلاته. تقدم KITN قراءة موثقة للمغرب عند تقاطع المعلومة والمعرفة والتحليل.",manifestoLink:"ادخل إلى المرصد",cityCaption:"المدينة ذاكرة حية",desertCaption:"الأفق مجال مفتوح",atlasCaption:"قوة التضاريس",observatoryLabel:"المرصد",observatoryOverline:"ما وراء العناوين",observatoryTitle:"اقرأ الحاضر.<br><em>افهم التحولات.</em>",observatoryText:"منصة للرصد والمعرفة تربط الوقائع والبيانات والأفكار، بعيداً عن الضجيج والأرقام الزخرفية.",panelNews:"الرصد الاستراتيجي",panelNewsTitle:"إشارات<br>التغيير.",panelData:"البيانات والمؤشرات",panelDataTitle:"المغرب<br>بالأرقام.",panelResearch:"المعرفة والبحث",panelResearchTitle:"عمق<br>الأفكار.",themesLabel:"القضايا الكبرى",themesOverline:"ست زوايا متكاملة",themesTitle:"افهم بلداً<br><em>بكل تعقيداته.</em>",themesText:"من المؤسسات إلى التوازنات الدولية، ستة محاور لتنظيم المعرفة وإضاءة تحولات المغرب.",theme1:"المؤسسات والحكامة",theme1d:"السياسات العمومية والمؤسسات والإصلاحات",theme2:"الاقتصاد والمالية العمومية",theme2d:"التوازنات والأسواق والاختيارات الاقتصادية",theme3:"المجتمع والتنمية البشرية",theme3d:"الديناميات الاجتماعية وجودة الحياة",theme4:"العلاقات الدولية والجيوسياسة",theme4d:"المغرب ضمن توازنات العالم",theme5:"الأمن والشؤون الداخلية",theme5d:"الأمن العام والوقاية والمرونة",theme6:"البحث العلمي",theme6d:"المنشورات والدراسات وإنتاج المعرفة",libraryOverline:"معرفة تبقى",libraryTitle:"عد إلى المصدر.<br><em>احتفظ بالأثر.</em>",libraryText:"تقارير ومنشورات ووثائق مرجعية وفرص رسمية: مكتبة منظمة للبحث والتحقق والتعمق.",libraryLink:"المكتبة الوثائقية <span>↗</span>",jobsLink:"المباريات والفرص <span>↗</span>",journalLabel:"المجلة",journalOverline:"خذ خطوة إلى الوراء",journalTitle:"السياق أولاً<br><em>قبل التعليق.</em>",journalText:"مختارات لمتابعة التحولات والعودة إلى المصادر ووضع كل موضوع في سياقه.",searchLabel:"استكشف القضايا الكبرى",searchPlaceholder:"ابحث عن موضوع…",journalNote:"KITN · المعلومة، المعرفة، الرؤية.",returnSite:"الدخول إلى البوابة الحالية <b>↗</b>",footerText:"المغرب من زوايا متعددة."
 },
 fr:{}
};
const $=s=>document.querySelector(s);
let current=0,playing=true,timer=null,progressTimer=null,started=0,lang="fr";
const heroImage=$("#hero-image"),duration=7800;
function renderChapter(index){
 current=(index+chapters.length)%chapters.length;
 const c=chapters[current];const t=lang==="ar"&&c.ar?c.ar:c;
 heroImage.classList.add("changing");
 window.setTimeout(()=>{heroImage.style.backgroundImage="url('"+c.image+"')";heroImage.setAttribute("aria-label",c.alt);heroImage.classList.remove("changing");},220);
 $("#chapter-kicker").textContent=t.kicker;$("#hero-title").innerHTML=t.title;$("#hero-description").textContent=t.description;$("#hero-caption").textContent=t.caption;
 $("#chapter-current").textContent=String(current+1).padStart(2,"0");$("#chapter-total").textContent=String(chapters.length).padStart(2,"0");
 $("#chapter-progress").style.width="0%";started=Date.now();
}
function stopTimers(){clearInterval(timer);clearInterval(progressTimer);timer=null;progressTimer=null}
function startTimers(){stopTimers();if(!playing||matchMedia("(prefers-reduced-motion: reduce)").matches)return;started=Date.now();timer=setInterval(()=>renderChapter(current+1),duration);progressTimer=setInterval(()=>{$("#chapter-progress").style.width=Math.min(100,((Date.now()-started)/duration)*100)+"%"},80)}
function setPlaying(value){playing=value;$("#autoplay-toggle").textContent=playing?"Ⅱ":"▶";$("#autoplay-toggle").setAttribute("aria-label",playing?"Mettre en pause le diaporama":"Reprendre le diaporama");$("#autoplay-toggle").title=playing?"Pause":"Lecture";if(playing)startTimers();else stopTimers()}
$("#prev-chapter").addEventListener("click",()=>{renderChapter(current-1);if(playing)startTimers()});
$("#next-chapter").addEventListener("click",()=>{renderChapter(current+1);if(playing)startTimers()});
$("#autoplay-toggle").addEventListener("click",()=>setPlaying(!playing));
document.addEventListener("visibilitychange",()=>{if(document.hidden)stopTimers();else if(playing)startTimers()});
const header=$("#site-header");window.addEventListener("scroll",()=>header.classList.toggle("scrolled",window.scrollY>70),{passive:true});
const menu=$("#primary-nav"),menuToggle=$(".menu-toggle");menuToggle.addEventListener("click",()=>{const open=menu.classList.toggle("open");menuToggle.setAttribute("aria-expanded",String(open))});menu.querySelectorAll("a").forEach(a=>a.addEventListener("click",()=>{menu.classList.remove("open");menuToggle.setAttribute("aria-expanded","false")}));
function switchLanguage(next){
 lang=next;const ar=lang==="ar";document.documentElement.lang=lang;document.documentElement.dir=ar?"rtl":"ltr";document.body.classList.toggle("rtl",ar);$(".language-toggle").textContent=ar?"FR":"ع";
 document.querySelectorAll("[data-i18n]").forEach(el=>{const key=el.dataset.i18n;if(ar&&translations.ar[key]!==undefined)el.innerHTML=translations.ar[key];else if(!ar&&el.dataset.original!==undefined)el.innerHTML=el.dataset.original});
 document.querySelectorAll("[data-i18n-placeholder]").forEach(el=>{if(!el.dataset.original)el.dataset.original=el.placeholder;el.placeholder=ar?(translations.ar[el.dataset.i18nPlaceholder]||el.dataset.original):el.dataset.original});
 renderChapter(current);
}
document.querySelectorAll("[data-i18n]").forEach(el=>el.dataset.original=el.innerHTML);
document.querySelectorAll("[data-i18n-placeholder]").forEach(el=>el.dataset.original=el.placeholder);
$(".language-toggle").addEventListener("click",()=>switchLanguage(lang==="fr"?"ar":"fr"));
$("#theme-search").addEventListener("input",event=>{const q=event.target.value.trim().toLocaleLowerCase();let visible=0;document.querySelectorAll(".theme-row").forEach(row=>{const match=!q||(row.textContent+" "+row.dataset.search).toLocaleLowerCase().includes(q);row.hidden=!match;if(match)visible++});$("#search-feedback").textContent=q?(visible+" résultat(s) dans les six pôles"):""});
renderChapter(0);startTimers();
