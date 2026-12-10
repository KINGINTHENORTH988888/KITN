from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from pipeline.collectors import collect_hespress_news, collect_rss_atom
from pipeline.config import SOURCES_FILE

DOMAINE_KEYWORDS: dict[str, tuple[str, ...]] = {
    "institutions_gouvernance": (
        "gouvernement", "conseil de gouvernement", "réforme", "politique publique",
        "administration", "parlement", "loi", "décret", "gouvernance", "service public",
        "الحكومة", "المجلس الحكومي", "إصلاح", "السياسات العمومية", "الإدارة",
        "البرلمان", "قانون", "مرسوم", "الحكامة",
    ),
    "economie_finances": (
        "économie", "croissance", "inflation", "investissement", "budget",
        "loi de finances", "fiscalité", "dette", "banque", "pouvoir d'achat", "exportation",
        "الاقتصاد", "النمو", "التضخم", "الاستثمار", "الميزانية", "قانون المالية",
        "الضرائب", "المديونية", "البنك", "القدرة الشرائية",
    ),
    "administration_territoriale": (
        "régionalisation", "collectivités territoriales", "commune", "conseil régional",
        "wali", "gouverneur", "développement territorial", "décentralisation",
        "الجهوية", "الجماعات الترابية", "الجماعة", "مجلس الجهة", "الوالي",
        "العامل", "التنمية المجالية", "اللامركزية",
    ),
    "interieur_securite": (
        "sécurité", "sécurité publique", "police", "dgsn", "gendarmerie",
        "protection civile", "intérieur", "prévention", "ordre public", "cybersécurité",
        "الأمن", "الأمن العمومي", "الشرطة", "الأمن الوطني", "الدرك الملكي",
        "الوقاية المدنية", "الداخلية", "الوقاية", "النظام العام",
    ),
    "relations_internationales": (
        "diplomatie", "coopération", "relations internationales", "accord",
        "partenariat", "sahara", "afrique", "union européenne", "sommet", "ambassade",
        "الدبلوماسية", "التعاون", "العلاقات الدولية", "اتفاقية", "شراكة",
        "الصحراء المغربية", "إفريقيا", "الاتحاد الأوروبي", "قمة",
    ),
    "societe": (
        "éducation", "enseignement", "université", "santé", "hôpital",
        "protection sociale", "démographie", "population", "jeunesse", "logement", "social",
        "التعليم", "التربية", "الجامعة", "الصحة", "المستشفى", "الحماية الاجتماعية",
        "الديمغرافيا", "السكان", "الشباب", "السكن",
    ),
}

EXCLUDE_KEYWORDS: tuple[str, ...] = (
    "football", "match", "mercato", "concert", "festival", "horoscope",
    "concours", "épisode", "saison", "télévision", "émission", "people", "célébrité",
    "كرة القدم", "مباراة", "البطولة", "الدوري", "مهرجان", "أغنية", "فيلم", "مسابقة", "حلقة",
)

RSS_BOILERPLATE_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"\s*The post\b.*?\bappeared first on\b.*$", re.IGNORECASE),
    re.compile(r"\s*appeared first on\s+.*$", re.IGNORECASE),
    re.compile(r"\s*ظهرت المقالة أولاً على\s+.*$"),
    re.compile(r"\s*ظهر المقال أولاً على\s+.*$"),
)

TRACKING_PARAMS = {
    "utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content", "fbclid", "gclid"
}


def clean_rss_text(text: str | None) -> str:
    cleaned = re.sub(r"\s+", " ", (text or "").strip())
    for pattern in RSS_BOILERPLATE_PATTERNS:
        cleaned = pattern.sub("", cleaned).strip()
    return re.sub(r"\s+", " ", cleaned).strip()


def normalize_url(url: str | None) -> str:
    if not url:
        return ""
    try:
        parts = urlsplit(url.strip())
    except ValueError:
        return ""
    if parts.scheme.lower() not in ("http", "https") or not parts.netloc:
        return ""
    kept = [(k, v) for k, v in parse_qsl(parts.query) if k.lower() not in TRACKING_PARAMS]
    return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), parts.path.rstrip("/"), urlencode(kept), ""))


def make_news_id(url: str | None, title: str, pub_date: str | None = None) -> str:
    clean_url = normalize_url(url)
    if clean_url:
        raw = f"url:{clean_url}"
    else:
        norm_title = re.sub(r"\s+", " ", (title or "").strip().lower())
        raw = f"title:{norm_title}|date:{(pub_date or '')[:10]}"
    return "veille_" + hashlib.sha256(raw.encode("utf-8")).hexdigest()[:14]


def detect_lang(text: str) -> str:
    return "ar" if re.search(r"[\u0600-\u06FF]", text or "") else "fr"


def detect_domaine(title: str, summary: str = "") -> str | None:
    hay = f"{title} {summary}".lower()
    best_domaine: str | None = None
    best_hits = 0
    for domaine, words in DOMAINE_KEYWORDS.items():
        hits = sum(1 for w in words if w.lower() in hay)
        if hits > best_hits:
            best_hits = hits
            best_domaine = domaine
    return best_domaine if best_hits > 0 else None


def is_noise(title: str, summary: str = "") -> bool:
    hay = f"{title} {summary}".lower()
    return any(bad.lower() in hay for bad in EXCLUDE_KEYWORDS)


def build_veille_alert(raw_item: dict, source_name: str, source_id: str) -> dict | None:
    title = clean_rss_text(raw_item.get("title"))
    summary = clean_rss_text(raw_item.get("summary"))
    url = normalize_url(raw_item.get("url"))

    if len(title) < 6 or not url:
        return None
    if is_noise(title, summary):
        return None

    domaine = detect_domaine(title, summary)
    if not domaine:
        return None

    pub_date = (raw_item.get("published_date") or "")[:10] or None
    now_iso = datetime.now(timezone.utc).isoformat(timespec="seconds")

    return {
        "id": make_news_id(url, title, pub_date),
        "titre": title,
        "resume": summary,
        "url": url,
        "date_publication": pub_date,
        "detecte_le": now_iso,
        "langue": detect_lang(f"{title} {summary}"),
        "domaine": domaine,
        "espace": "veille",
        "source_id": source_id,
        "source_nom": source_name,
    }


def deduplicate_alerts(existing_items: list[dict], new_items: list[dict]) -> list[dict]:
    merged: dict[str, dict] = {}
    for item in existing_items:
        item_id = item.get("id") or make_news_id(
            item.get("url"),
            item.get("titre") or item.get("titre_original") or "",
            item.get("date_publication"),
        )
        merged[item_id] = item

    for item in new_items:
        item_id = item.get("id")
        if not item_id:
            continue
        if item_id not in merged:
            merged[item_id] = item
        else:
            merged[item_id]["detecte_le"] = item.get("detecte_le") or merged[item_id].get("detecte_le")

    return list(merged.values())


def run_veille_bot(
    existing_alerts: list[dict] | None = None,
    include_disabled_hespress: bool = False,
) -> list[dict]:
    if not SOURCES_FILE.exists():
        return deduplicate_alerts(existing_alerts or [], [])

    sources = json.loads(SOURCES_FILE.read_text(encoding="utf-8"))
    if not isinstance(sources, list):
        return deduplicate_alerts(existing_alerts or [], [])

    collected_alerts: list[dict] = []
    for src in sources:
        if not isinstance(src, dict):
            continue
        space = (src.get("target_space") or src.get("space") or "").lower()
        if space != "veille":
            continue

        sid = str(src.get("id") or "")
        enabled = bool(src.get("enabled", False))
        if not enabled and not (include_disabled_hespress and sid == "hespress_ar"):
            continue

        stype = (src.get("type") or "").lower()
        source_name = str(src.get("name") or sid)

        try:
            if sid.startswith("hespress") or stype == "hespress_news":
                raw_items = collect_hespress_news(src)
            elif stype == "rss_atom":
                raw_items = collect_rss_atom(src)
            else:
                continue
        except Exception:
            continue

        for raw in raw_items:
            if not isinstance(raw, dict):
                continue
            alert = build_veille_alert(
                {
                    "title": raw.get("title"),
                    "summary": raw.get("abstract") or raw.get("summary") or "",
                    "url": raw.get("url"),
                    "published_date": raw.get("published_date"),
                },
                source_name=source_name,
                source_id=sid,
            )
            if alert:
                collected_alerts.append(alert)

    return deduplicate_alerts(existing_alerts or [], collected_alerts)


if __name__ == "__main__":
    alerts = run_veille_bot(include_disabled_hespress=True)
    print(f"Alertes veille collectées : {len(alerts)}")
    for idx, alert in enumerate(alerts, start=1):
        print(
            f"{idx}. [{alert.get('domaine')}] ({alert.get('source_nom')}) "
            f"{alert.get('titre')} -> {alert.get('url')}"
        )
