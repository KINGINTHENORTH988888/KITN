import hashlib
import json
import logging
import re
import time
from datetime import datetime, timezone
from typing import Any
from urllib.parse import urljoin, urlparse

import feedparser
import requests
from bs4 import BeautifulSoup

USER_AGENT = "KITN-VeilleBot/1.0 (+https://kitn.pages.dev)"
logger = logging.getLogger(__name__)

VEILLE_FEEDS: list[dict[str, Any]] = [
    {
        "id": "map_fr",
        "enabled": False,
        "disabled_reason": "HTTP 403 during isolated preview on 2026-12-12; paused pending source-side access restoration.",
        "nom": "MAP — Maghreb Arabe Presse (FR)",
        "url": "https://www.mapnews.ma/fr/rss.xml",
        "langue": "fr",
        "priorite_source": "tres_elevee",
        "officiel": True,
        "domaine_defaut": "institutions_gouvernance",
    },
    {
        "id": "map_ar",
        "enabled": False,
        "disabled_reason": "HTTP 403 during isolated preview on 2026-12-12; paused pending source-side access restoration.",
        "nom": "وكالة المغرب العربي للأنباء — MAP (AR)",
        "url": "https://www.mapnews.ma/ar/rss.xml",
        "langue": "ar",
        "priorite_source": "tres_elevee",
        "officiel": True,
        "domaine_defaut": "institutions_gouvernance",
    },
    {
        "id": "hespress_fr",
        "nom": "Hespress FR",
        "url": "https://fr.hespress.com/feed",
        "langue": "fr",
        "priorite_source": "elevee",
        "officiel": False,
        "domaine_defaut": "institutions_gouvernance",
    },
    {
        "id": "hespress_ar",
        "nom": "هسبريس — Hespress (AR)",
        "url": "https://www.hespress.com/feed",
        "langue": "ar",
        "priorite_source": "tres_elevee",
        "officiel": False,
        "domaine_defaut": "institutions_gouvernance",
    },
    {
        "id": "medias24",
        "enabled": False,
        "disabled_reason": "HTTP 403 during isolated preview on 2026-12-12; paused pending source-side access restoration.",
        "nom": "Médias24",
        "url": "https://medias24.com/feed/",
        "langue": "fr",
        "priorite_source": "tres_elevee",
        "officiel": False,
        "domaine_defaut": "economie_finances_publiques",
    },
    {
        "id": "lematin",
        "enabled": False,
        "disabled_reason": "HTTP 404 during isolated preview on 2026-12-12; paused pending verification of a valid feed endpoint.",
        "nom": "Le Matin",
        "url": "https://lematin.ma/feed",
        "langue": "fr",
        "priorite_source": "elevee",
        "officiel": False,
        "domaine_defaut": "institutions_gouvernance",
    },
    {
        "id": "alyaoum24",
        "enabled": False,
        "disabled_reason": "HTTP 403 during isolated preview on 2026-12-12; paused pending source-side access restoration.",
        "nom": "اليوم 24",
        "url": "https://alyaoum24.com/feed",
        "langue": "ar",
        "priorite_source": "elevee",
        "officiel": False,
        "domaine_defaut": "institutions_gouvernance",
    },
    {
        "id": "hibapress_ar",
        "enabled": False,
        "disabled_reason": "HTTP 403 during isolated preview on 2026-12-12; paused pending source-side access restoration.",
        "nom": "هبة بريس",
        "url": "https://ar.hibapress.com/feed",
        "langue": "ar",
        "priorite_source": "elevee",
        "officiel": False,
        "domaine_defaut": "institutions_gouvernance",
    },
]

DOMAINES_MOTS_CLES: dict[str, dict[str, list[str]]] = {
    "institutions_gouvernance": {
        "fr": [
            "gouvernement",
            "conseil de gouvernement",
            "réforme institutionnelle",
            "politique publique",
            "réforme administrative",
            "décret",
            "projet de loi",
            "adoption d'un projet de loi",
            "conseil des ministres",
            "fonction publique",
            "modernisation de l'administration",
            "gouvernance",
            "stratégie nationale",
            "dialogue social",
            "bulletin officiel",
            "chef du gouvernement",
            "parlement",
        ],
        "ar": [
            "الحكومة",
            "المجلس الحكومي",
            "إصلاح المؤسسات",
            "السياسات العمومية",
            "الإصلاح الإداري",
            "مرسوم",
            "مشروع قانون",
            "المصادقة على مشروع قانون",
            "المجلس الوزاري",
            "الوظيفة العمومية",
            "تحديث الإدارة",
            "الحكامة",
            "الاستراتيجية الوطنية",
            "الحوار الاجتماعي",
            "رئيس الحكومة",
            "البرلمان",
        ],
    },
    "economie_finances_publiques": {
        "fr": [
            "croissance économique",
            "produit intérieur brut",
            "pib",
            "inflation",
            "pouvoir d'achat",
            "budget de l'état",
            "loi de finances",
            "déficit budgétaire",
            "dette publique",
            "investissement public",
            "investissement privé",
            "fiscalité",
            "taux directeur",
            "commerce extérieur",
            "exportations",
            "importations",
            "bank al-maghrib",
            "finances publiques",
        ],
        "ar": [
            "النمو الاقتصادي",
            "الناتج الداخلي الإجمالي",
            "التضخم",
            "القدرة الشرائية",
            "ميزانية الدولة",
            "قانون المالية",
            "العجز المالي",
            "الدين العمومي",
            "الاستثمار العمومي",
            "الاستثمار الخاص",
            "الضرائب",
            "سعر الفائدة الرئيسي",
            "التجارة الخارجية",
            "الصادرات",
            "الواردات",
            "بنك المغرب",
        ],
    },
    "administration_territoriale": {
        "fr": [
            "régionalisation avancée",
            "décentralisation",
            "déconcentration",
            "collectivités territoriales",
            "conseil régional",
            "conseil communal",
            "développement territorial",
            "développement régional",
            "programme de développement",
            "gouvernance locale",
            "finances locales",
            "aménagement du territoire",
        ],
        "ar": [
            "الجهوية المتقدمة",
            "اللامركزية",
            "اللاتمركز الإداري",
            "الجماعات الترابية",
            "مجلس الجهة",
            "المجلس الجماعي",
            "التنمية الترابية",
            "التنمية الجهوية",
            "برنامج التنمية",
            "الحكامة المحلية",
            "المالية المحلية",
            "إعداد التراب",
        ],
    },
    "emploi_travail": {
        "fr": [
            "emploi",
            "chômage",
            "marché du travail",
            "recrutement public",
            "concours de recrutement",
            "fonction publique",
            "postes budétaires",
            "création d'emplois",
            "formation professionnelle",
            "statut des fonctionnaires",
            "dialogue social",
            "salaire minimum",
            "smig",
        ],
        "ar": [
            "التشغيل",
            "البطالة",
            "سوق الشغل",
            "التوظيف العمومي",
            "مباريات التوظيف",
            "الوظيفة العمومية",
            "المناصب المالية",
            "إحداث مناصب الشغل",
            "التكوين المهني",
            "النظام الأساسي للموظفين",
            "الحوار الاجتماعي",
            "الحد الأدنى للأجور",
        ],
    },
    "interieur_securite": {
        "fr": [
            "ministère de l'intérieur",
            "sécurité publique",
            "protection civile",
            "administration territoriale",
            "prévention des risques",
            "gestion des crises",
            "sécurité civile",
            "services déconcentrés",
            "gestion des catastrophes",
            "sûreté nationale",
            "gendarmerie royale",
        ],
        "ar": [
            "وزارة الداخلية",
            "الأمن العمومي",
            "الوقاية المدنية",
            "الإدارة الترابية",
            "الوقاية من المخاطر",
            "تدبير الأزمات",
            "الأمن المدني",
            "المصالح اللاممركزة",
            "تدبير الكوارث",
            "الأمن الوطني",
        ],
    },
    "relations_internationales_diplomatie": {
        "fr": [
            "diplomatie marocaine",
            "relations bilatérales",
            "coopération internationale",
            "accord de coopération",
            "partenariat stratégique",
            "relations maroc-afrique",
            "relations maroc-union européenne",
            "sommet international",
            "diplomatie économique",
            "relations extérieures",
            "sahara marocain",
        ],
        "ar": [
            "الدبلوماسية المغربية",
            "العلاقات الثنائية",
            "التعاون الدولي",
            "اتفاقية التعاون",
            "الشراكة الاستراتيجية",
            "العلاقات المغربية الإفريقية",
            "العلاقات المغربية الأوروبية",
            "قمة دولية",
            "الدبلوماسية الاقتصادية",
            "العلاقات الخارجية",
            "الصحراء المغربية",
        ],
    },
    "societe_developpement_humain": {
        "fr": [
            "éducation nationale",
            "réforme de l'enseignement",
            "enseignement supérieur",
            "santé publique",
            "protection sociale",
            "couverture médicale",
            "démographie",
            "pauvreté",
            "inégalités sociales",
            "développement humain",
            "jeunesse",
            "habitat",
        ],
        "ar": [
            "التعليم الوطني",
            "إصلاح التعليم",
            "التعليم العالي",
            "الصحة العمومية",
            "الحماية الاجتماعية",
            "التغطية الصحية",
            "الديموغرافيا",
            "الفقر",
            "الفوارق الاجتماعية",
            "التنمية البشرية",
            "الشباب",
            "السكن",
        ],
    },
}

INSTITUTIONS_MAROC = [
    "Chef du Gouvernement",
    "Secrétariat général du gouvernement",
    "Ministère de l'Économie et des Finances",
    "Haut-Commissariat au Plan",
    "Bank Al-Maghrib",
    "Ministère de l'Intérieur",
    "Ministère des Affaires étrangères",
    "Conseil économique, social et environnemental",
    "Parlement",
    "Chambre des représentants",
    "Chambre des conseillers",
    "Conseil de la concurrence",
    "Office des changes",
    "AMMC",
    "رئاسة الحكومة",
    "الأمانة العامة للحكومة",
    "وزارة الاقتصاد والمالية",
    "المندوبية السامية للتخطيط",
    "بنك المغرب",
    "وزارة الداخلية",
    "وزارة الشؤون الخارجية",
    "المجلس الاقتصادي والاجتماعي والبيئي",
]

_TAG_RE = re.compile(r"<[^>]+>")
_WS_RE = re.compile(r"\s+")
_AR_DIACRITICS = re.compile(r"[\u064B-\u065F\u0670]")
_PUNCT_RE = re.compile(r"[^\w\s\u0600-\u06FF]", re.UNICODE)
_NUM_RE = re.compile(r"\b\d+(?:[.,]\d+)?\s*(?:%|milliards?|millions?|mdh|mad|dh|مليار|مليون|درهم)?\b", re.IGNORECASE)


def clean_rss_text(val: Any) -> str:
    if not val:
        return ""
    text = str(val)
    if "<" in text and ">" in text:
        text = BeautifulSoup(_TAG_RE.sub(" ", text), "html.parser").get_text(" ")
    return _WS_RE.sub(" ", text).strip()


def normaliser_arabe(texte: str) -> str:
    t = _AR_DIACRITICS.sub("", texte or "")
    t = re.sub(r"[إأآا]", "ا", t)
    t = re.sub(r"[ىي]", "ي", t)
    t = t.replace("ة", "ه")
    return t


def normaliser_recherche(texte: str, langue: str = "") -> str:
    t = (texte or "").lower().strip()
    if langue.startswith("ar") or re.search(r"[\u0600-\u06FF]", t):
        t = normaliser_arabe(t)
    t = _PUNCT_RE.sub(" ", t)
    return _WS_RE.sub(" ", t).strip()


def extraire_article_html(url: str, timeout: int = 10) -> dict[str, str]:
    """Extract clean article text, main image and author when allowed and reachable."""
    if not url:
        return {"texte": "", "image": "", "auteur": ""}
    try:
        resp = requests.get(
            url,
            headers={"User-Agent": USER_AGENT, "Accept-Language": "fr,ar;q=0.9,en;q=0.7"},
            timeout=timeout,
        )
        if resp.status_code != 200 or not resp.text:
            return {"texte": "", "image": "", "auteur": ""}
        soup = BeautifulSoup(resp.text, "html.parser")
        for tag in soup(["script", "style", "nav", "footer", "header", "aside", "noscript", "form"]):
            tag.decompose()

        container = soup.find("article") or soup.find("main") or soup.body
        paragraphs = []
        if container:
            for p in container.find_all("p"):
                txt = clean_rss_text(p.get_text(" "))
                if len(txt) >= 35:
                    paragraphs.append(txt)

        texte = " ".join(paragraphs)[:2500].strip()

        image = ""
        og_img = soup.find("meta", property="og:image")
        if og_img and og_img.get("content"):
            image = urljoin(url, str(og_img["content"]).strip())
        elif container:
            img_tag = container.find("img")
            if img_tag and img_tag.get("src"):
                image = urljoin(url, str(img_tag["src"]).strip())

        auteur = ""
        meta_author = soup.find("meta", attrs={"name": "author"})
        if meta_author and meta_author.get("content"):
            auteur = clean_rss_text(meta_author["content"])

        return {"texte": texte, "image": image, "auteur": auteur}
    except Exception:
        return {"texte": "", "image": "", "auteur": ""}


def _extraire_institutions(texte_brut: str) -> list[str]:
    trouvees = []
    norm_txt = normaliser_recherche(texte_brut)
    for inst in INSTITUTIONS_MAROC:
        if normaliser_recherche(inst) in norm_txt:
            trouvees.append(inst)
    return list(dict.fromkeys(trouvees))


def _extraire_chiffres(texte_brut: str) -> list[str]:
    matches = _NUM_RE.findall(texte_brut or "")
    cleaned = [clean_rss_text(m) for m in matches if clean_rss_text(m)]
    return list(dict.fromkeys(cleaned))[:8]


def _construire_resumes(titre: str, contenu: str) -> dict[str, Any]:
    base = clean_rss_text(contenu or titre)
    if not base:
        return {
            "resume_court": "",
            "resume_detaille": "",
            "faits_essentiels": [],
            "chiffres_cles": [],
            "institutions_concernees": [],
        }

    phrases = [p.strip() for p in re.split(r"(?<=[.!?؟])\s+", base) if len(p.strip()) > 15]
    if not phrases:
        phrases = [base]

    resume_court = " ".join(phrases[:2])[:260].strip()
    resume_detaille = " ".join(phrases[:6])[:900].strip()
    faits_essentiels = phrases[:4]
    chiffres_cles = _extraire_chiffres(base)
    institutions = _extraire_institutions(f"{titre} {base}")

    return {
        "resume_court": resume_court,
        "resume_detaille": resume_detaille,
        "faits_essentiels": faits_essentiels,
        "chiffres_cles": chiffres_cles,
        "institutions_concernees": institutions,
    }


def analyser_et_classifier(
    titre: str,
    contenu: str,
    langue: str,
    source_meta: dict[str, Any],
) -> dict[str, Any]:
    norm_t = normaliser_recherche(titre, langue)
    norm_c = normaliser_recherche(contenu, langue)
    scores: dict[str, float] = {}
    mots_cles_trouves: list[str] = []

    for dom, d_kws in DOMAINES_MOTS_CLES.items():
        s = 0.0
        for kw in d_kws.get("fr", []) + d_kws.get("ar", []):
            kw_n = normaliser_recherche(kw, langue)
            if not kw_n:
                continue
            in_t = kw_n in norm_t
            in_c = kw_n in norm_c
            if in_t or in_c:
                s += (2.5 if in_t else 1.0)
                mots_cles_trouves.append(kw)
        if s > 0:
            scores[dom] = round(s, 2)

    if scores:
        ordonnes = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        domaine_principal = ordonnes[0][0]
        domaines_secondaires = [d for d, _ in ordonnes[1:3]]
    else:
        domaine_principal = source_meta.get("domaine_defaut") or "institutions_gouvernance"
        domaines_secondaires = []

    prio_map = {"tres_elevee": 3.0, "elevee": 1.8, "complementaire": 0.8}
    score_pertinence = round(
        sum(scores.values())
        + prio_map.get(str(source_meta.get("priorite_source") or "elevee"), 1.0)
        + (1.5 if source_meta.get("officiel") else 0.0),
        2,
    )

    if score_pertinence >= 5.0 or (source_meta.get("officiel") and score_pertinence >= 3.0):
        niveau_pertinence = "elevee"
    elif score_pertinence >= 2.0:
        niveau_pertinence = "moyenne"
    else:
        niveau_pertinence = "faible"

    if source_meta.get("officiel") and niveau_pertinence in ("elevee", "moyenne") and mots_cles_trouves:
        statut_workflow = "verifiee"
    elif mots_cles_trouves and niveau_pertinence == "elevee" and contenu:
        statut_workflow = "a_verifier"
    else:
        statut_workflow = "a_verifier"

    return {
        "domaine": domaine_principal,
        "domaines_secondaires": domaines_secondaires,
        "mots_cles": sorted(set(mots_cles_trouves)),
        "score_pertinence": score_pertinence,
        "niveau_pertinence": niveau_pertinence,
        "statut_workflow": statut_workflow,
    }


def _parser_date_entree(entry: Any, now_iso: str) -> str:
    for attr in ("published_parsed", "updated_parsed"):
        parsed = getattr(entry, attr, None)
        if parsed:
            try:
                dt = datetime(*parsed[:6], tzinfo=timezone.utc)
                return dt.strftime("%Y-%m-%d")
            except Exception:
                pass
    raw_dt = str(getattr(entry, "published", "") or getattr(entry, "updated", "") or "").strip()
    if re.match(r"^\d{4}-\d{2}-\d{2}", raw_dt):
        return raw_dt[:10]
    return now_iso[:10]


def run_veille_bot(
    include_disabled_hespress: bool = False,
    enrich_html: bool = True,
    max_items_per_feed: int = 25,
    diagnostics: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Collect RSS items and optionally expose per-feed operational counters.

    Diagnostics contain feed IDs and aggregate counters only; never URLs,
    response bodies, article content, or credentials.
    """
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    alerts: list[dict[str, Any]] = []
    seen_urls: set[str] = set()

    for feed_cfg in VEILLE_FEEDS:
        fid = str(feed_cfg["id"])
        if fid.startswith("hespress") and not include_disabled_hespress:
            continue
        if feed_cfg.get("enabled", True) is False:
            metric = {
                "feed_id": fid,
                "language": str(feed_cfg.get("langue") or ""),
                "status": "disabled",
                "http_status": None,
                "fetched_entries": 0,
                "selected_entries": 0,
                "examined_entries": 0,
                "accepted_entries": 0,
                "duplicate_entries": 0,
                "invalid_entries": 0,
                "parser_warning": False,
                "error_type": "",
                "duration_ms": 0,
                "disabled_reason": str(feed_cfg.get("disabled_reason") or "Manually disabled."),
            }
            if diagnostics is not None:
                diagnostics.append(metric)
            logger.info(
                "KITN_RSS_FEED_DIAGNOSTIC %s",
                json.dumps(metric, ensure_ascii=False, sort_keys=True),
            )
            continue

        started = time.monotonic()
        metric: dict[str, Any] = {
            "feed_id": fid,
            "language": str(feed_cfg.get("langue") or ""),
            "status": "pending",
            "http_status": None,
            "fetched_entries": 0,
            "selected_entries": 0,
            "examined_entries": 0,
            "accepted_entries": 0,
            "duplicate_entries": 0,
            "invalid_entries": 0,
            "parser_warning": False,
            "error_type": "",
            "duration_ms": 0,
        }
        try:
            response = requests.get(
                str(feed_cfg["url"]),
                headers={"User-Agent": USER_AGENT},
                timeout=10,
            )
            http_status = getattr(response, "status_code", None)
            metric["http_status"] = http_status if isinstance(http_status, int) else None
            response.raise_for_status()
            parsed = feedparser.parse(response.content)
            metric["parser_warning"] = bool(getattr(parsed, "bozo", False))
            entries = list(getattr(parsed, "entries", []) or [])
            metric["fetched_entries"] = len(entries)
            selected_entries = entries[:max(0, max_items_per_feed)]
            metric["selected_entries"] = len(selected_entries)

            for entry in selected_entries:
                metric["examined_entries"] += 1
                titre = clean_rss_text(getattr(entry, "title", ""))
                url = str(getattr(entry, "link", "") or "").strip()
                if not titre or not url:
                    metric["invalid_entries"] += 1
                    continue
                if url in seen_urls:
                    metric["duplicate_entries"] += 1
                    continue
                seen_urls.add(url)

                extrait = clean_rss_text(
                    getattr(entry, "summary", "")
                    or (entry.get("content", [{}])[0].get("value") if isinstance(entry.get("content"), list) and entry.get("content") else "")
                )
                html_data = extraire_article_html(url) if enrich_html else {"texte": "", "image": "", "auteur": ""}
                contenu_complet = html_data["texte"] or extrait
                langue = str(feed_cfg.get("langue") or ("ar" if re.search(r"[\u0600-\u06FF]", titre + contenu_complet) else "fr"))
                pub_date = _parser_date_entree(entry, now_iso)
                auteur = html_data["auteur"] or clean_rss_text(getattr(entry, "author", ""))

                classification = analyser_et_classifier(titre, contenu_complet or extrait, langue, feed_cfg)
                resumes = _construire_resumes(titre, contenu_complet or extrait)

                alert_id = "veille_" + hashlib.sha256(url.encode("utf-8")).hexdigest()[:14]
                host = urlparse(url).hostname or ""
                alerts.append({
                    "id": alert_id,
                    "titre": titre,
                    "url": url,
                    "domaine_site": host,
                    "source_id": fid,
                    "source_nom": feed_cfg["nom"],
                    "langue": langue,
                    "date_publication": pub_date,
                    "auteur": auteur,
                    "image_url": html_data["image"],
                    "texte_extrait": contenu_complet[:1500],
                    "resume": resumes["resume_court"],
                    "resume_court": resumes["resume_court"],
                    "resume_detaille": resumes["resume_detaille"],
                    "faits_essentiels": resumes["faits_essentiels"],
                    "chiffres_cles": resumes["chiffres_cles"],
                    "institutions_concernees": resumes["institutions_concernees"],
                    "domaine": classification["domaine"],
                    "domaines_secondaires": classification["domaines_secondaires"],
                    "mots_cles": classification["mots_cles"],
                    "score_pertinence": classification["score_pertinence"],
                    "niveau_pertinence": classification["niveau_pertinence"],
                    "statut_workflow": classification["statut_workflow"],
                    "detecte_le": now_iso,
                })
                metric["accepted_entries"] += 1

            metric["status"] = "warning" if metric["parser_warning"] else "ok"
        except Exception as exc:
            metric["status"] = "error"
            metric["error_type"] = type(exc).__name__
        finally:
            metric["duration_ms"] = int((time.monotonic() - started) * 1000)
            if diagnostics is not None:
                diagnostics.append(metric)
            logger.info(
                "KITN_RSS_FEED_DIAGNOSTIC %s",
                json.dumps(metric, ensure_ascii=False, sort_keys=True),
            )

    return alerts
