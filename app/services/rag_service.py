import math
import re
from typing import Any
from sqlalchemy.orm import Session, joinedload

from app.models import ApprovedInformationSource, GovernmentScheme


# Multilingual & code-mixed keyword normalization to English canonical retrieval terms
MULTILINGUAL_SYNONYMS: dict[str, list[str]] = {
    "scholarship": [
        "scholarship", "scholarships", "vidyarthi", "vidya", "upakara", "chhatravritti",
        "udavithogai", "vidyadhan", "shishyavritti", "btech", "b.tech", "engineering",
        "degree", "diploma", "college", "tuition", "fee", "chaduvutunna", "chaduvu",
        "student", "students", "padhai", "padhna", "kalvi", "shikshan", "financial assistance",
        "స్కాలర్‌షిప్", "విద్యార్థి", "చదువు", "छात्रवृत्ति", "पढ़ाई", "உதவித்தொகை", "ವಿದ್ಯಾರ್ಥಿವೇತನ",
    ],
    "farmer": [
        "farmer", "farmers", "kisan", "rythu", "raitu", "vivasayi", "krishi", "kheti",
        "crop", "fasal", "agriculture", "land", "paddy", "bima", "insurance", "samman",
        "రైతు", "వ్యవసాయం", "किसान", "खेती", "फसल", "விவசாயி", "ರೈತ", "കർഷകൻ", "शेतकरी", "কৃষক",
    ],
    "pension": [
        "pension", "old age", "senior", "elderly", "vridha", "vriddha", "aasara",
        "mudiyoor", "retired", "60", "vruddha", "పెన్షన్", "వృద్ధాప్య", "पेंशन", "वृद्धावस्था", "ஓய்வூதியம்", "ಪಿಂಚಣಿ",
    ],
    "employment": [
        "job", "jobs", "employment", "career", "skill", "training", "udyogam", "udyog",
        "rojgar", "naukri", "velai", "kaam", "apprenticeship", "unemployed", "graduate",
        "ఉద్యోగం", "నైపుణ్యం", "रोजगार", "नौकरी", "வேலை", "ಉದ್ಯೋಗ", "തൊഴിൽ", "नोकरी", "চাকরি",
    ],
    "health": [
        "health", "hospital", "medical", "treatment", "insurance", "ayushman", "aarogya",
        "arogyasri", "pmjay", "illness", "surgery", "doctor", "ఆరోగ్యం", "ఆసుపత్రి", "स्वास्थ्य", "अस्पताल", "மருத்துவம்",
    ],
    "housing": [
        "house", "housing", "home", "awas", "pmay", "illu", "ghar", "veedu", "mane",
        "pucca", "shelter", "ఇల్లు", "आवास", "घर", "வீடு", "ಮನೆ", "വീடு", "घरकुल", "বাড়ি",
    ],
    "women": [
        "women", "woman", "girl", "girls", "mahila", "shakti", "shg", "livelihood",
        "lady", "female", "pragati", "మహిళ", "महिला", "பெண்கள்", "ಮಹಿಳೆ", "സ്ത്രീ", "নারী",
    ],
}


STOP_WORDS = {
    "a", "an", "the", "is", "are", "am", "i", "me", "my", "we", "you", "your",
    "in", "on", "at", "to", "for", "of", "from", "with", "about", "tell", "give",
    "want", "need", "looking", "find", "check", "can", "get", "how", "what", "which",
    "scheme", "schemes", "yojana", "government", "govt", "subsidy", "grant", "free",
    "eligible", "eligibility", "qualified", "apply", "information", "details", "help",
    "switch", "english", "telugu", "hindi", "tamil", "kannada", "malayalam", "marathi", "bengali",
}


def _tokenize(text: str) -> list[str]:
    lowered = (text or "").lower()
    raw_tokens = [t for t in re.findall(r"[\w\u0900-\u0d7f]+", lowered) if t not in STOP_WORDS and len(t) > 1]
    expanded = list(raw_tokens)
    for canonical, variants in MULTILINGUAL_SYNONYMS.items():
        for v in variants:
            if v in lowered:
                expanded.append(canonical)
    return expanded


def get_approved_schemes_query(db: Session):
    """Strictly returns ONLY schemes where BOTH the scheme AND its source are admin-approved."""
    return (
        db.query(GovernmentScheme)
        .join(ApprovedInformationSource, GovernmentScheme.source_id == ApprovedInformationSource.id)
        .options(
            joinedload(GovernmentScheme.category),
            joinedload(GovernmentScheme.source),
            joinedload(GovernmentScheme.criteria),
            joinedload(GovernmentScheme.required_documents),
        )
        .filter(
            GovernmentScheme.verification_status == "approved",
            ApprovedInformationSource.approval_status == "approved",
        )
    )


def search_approved_schemes(
    db: Session,
    query: str = "",
    category_slug: str = "",
    state: str = "",
    audience: str = "",
    sort_by: str = "relevance",
    limit: int = 20,
) -> list[dict[str, Any]]:
    schemes = get_approved_schemes_query(db).all()
    q_tokens = set(_tokenize(query))

    results: list[dict[str, Any]] = []
    for s in schemes:
        if category_slug and s.category and s.category.slug != category_slug:
            continue
        if state and state.lower() != "all":
            s_state = (s.state or "").lower()
            if "all india" not in s_state and state.lower() not in s_state:
                continue
        if audience and audience.lower() != "all":
            if audience.lower() not in (s.target_audience or "").lower() and audience.lower() not in (s.keywords or "").lower():
                continue

        score = 0.0
        if q_tokens:
            doc_text = " ".join([
                s.title or "",
                s.description or "",
                s.benefits or "",
                s.target_audience or "",
                s.keywords or "",
                s.category.name if s.category else "",
                s.source.extracted_text if s.source and s.source.extracted_text else "",
            ])
            doc_tokens = _tokenize(doc_text)
            doc_set = set(doc_tokens)
            overlap = q_tokens.intersection(doc_set)
            if not overlap:
                # Partial substring fallback for short queries
                q_lower = query.lower().strip()
                if q_lower and q_lower in doc_text.lower():
                    score = 1.5
                else:
                    continue
            else:
                tf = sum(doc_tokens.count(t) for t in overlap)
                score = len(overlap) * 2.5 + math.log1p(tf)
                if query.lower().strip() in (s.title or "").lower():
                    score += 5.0
                # Prevent single generic token overlaps on multi-word unknown queries
                if len(q_tokens) >= 3 and len(overlap) < 2 and score < 4.5:
                    continue
        else:
            score = float(s.popularity_score or 50) / 10.0

        results.append({"scheme": s, "score": round(score, 3)})

    if sort_by == "popularity":
        results.sort(key=lambda r: (r["scheme"].popularity_score, r["score"]), reverse=True)
    elif sort_by == "newest":
        results.sort(key=lambda r: r["scheme"].last_verified_date or "", reverse=True)
    elif sort_by == "title":
        results.sort(key=lambda r: r["scheme"].title.lower())
    else:
        results.sort(key=lambda r: (r["score"], r["scheme"].popularity_score), reverse=True)

    return results[:limit]


def retrieve_rag_context(db: Session, query: str, active_scheme_id: int | None = None, top_k: int = 3) -> list[dict[str, Any]]:
    """Retrieve approved scheme & source chunks for grounded AI answers."""
    hits = search_approved_schemes(db, query=query, limit=top_k) if query.strip() else []
    if active_scheme_id:
        active = get_approved_schemes_query(db).filter(GovernmentScheme.id == active_scheme_id).first()
        if active:
            # Keep the active journey scheme pinned at index 0 unless user explicitly matches a different scheme strongly
            strong_switch = hits and hits[0]["scheme"].id != active.id and hits[0]["score"] >= 6.0
            if not strong_switch:
                hits = [h for h in hits if h["scheme"].id != active.id]
                hits.insert(0, {"scheme": active, "score": 10.0})
                hits = hits[:top_k]

    chunks = []
    for h in hits:
        s: GovernmentScheme = h["scheme"]
        chunks.append({
            "scheme_id": s.id,
            "scheme_code": s.scheme_code,
            "title": s.title,
            "slug": s.slug,
            "category": s.category.name if s.category else "",
            "state": s.state,
            "benefits": s.benefits,
            "official_url": s.official_url,
            "source_title": s.source.title if s.source else "Approved Reference",
            "source_publisher": s.source.publisher if s.source else "",
            "last_verified_date": s.last_verified_date,
            "is_sample_demo": s.is_sample_demo,
            "score": h["score"],
            "scheme": s,
        })
    return chunks
