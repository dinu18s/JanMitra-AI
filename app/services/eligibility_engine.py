import json
from typing import Any
from app.models import GovernmentScheme


DISCLAIMER_TEXT = (
    "Informational Guidance Only: AI for Citizen compares your voluntarily provided inputs against "
    "published reference criteria. This is NOT an official government eligibility decision. Final "
    "verification and approval are made solely by the concerned government authority."
)

FIELD_QUESTIONS_META: dict[str, dict[str, Any]] = {
    "age_group": {
        "label": "Age Group",
        "prompt": "What is your age group?",
        "options": ["under_18", "18-25", "26-40", "41-59", "60_plus"],
    },
    "state": {
        "label": "State / Union Territory",
        "prompt": "Which state or union territory do you reside or study in?",
        "options": [
            "Telangana", "Andhra Pradesh", "Tamil Nadu", "Karnataka",
            "Maharashtra", "Kerala", "West Bengal", "Uttar Pradesh", "Other",
        ],
    },
    "district": {
        "label": "District",
        "prompt": "Which district are you located in? (Optional, helps localize guidance)",
        "options": [],
    },
    "occupation": {
        "label": "Occupation / Primary Activity",
        "prompt": "What is your current occupation or primary activity?",
        "options": ["student", "farmer", "unemployed", "salaried", "business", "senior_retired", "other"],
    },
    "education_level": {
        "label": "Education Level",
        "prompt": "What is your current or highest education level?",
        "options": ["school", "intermediate", "diploma", "btech", "undergraduate", "postgraduate"],
    },
    "student_status": {
        "label": "Student Enrollment Status",
        "prompt": "Are you currently enrolled in a recognized school, college, or university?",
        "options": ["enrolled", "not_enrolled"],
    },
    "income_category": {
        "label": "Annual Family Income Category",
        "prompt": "What is your approximate annual household income bracket?",
        "options": ["bpl", "below_1l", "below_2.5l", "2.5l_to_5l", "5l_to_8l", "above_8l"],
    },
    "land_holding": {
        "label": "Cultivable Land Holding",
        "prompt": "Does your family hold cultivable agricultural land in official land records?",
        "options": ["yes", "no"],
    },
}


def _normalize_val(val: Any) -> str:
    return str(val or "").strip().lower().replace(" ", "_")


def _evaluate_single_criterion(criterion, user_value: Any) -> str:
    """Returns 'matched', 'not_matched', or 'unverified'."""
    if user_value is None or str(user_value).strip() == "":
        return "unverified"

    op = (criterion.operator or "in").lower()
    if op == "any" or _normalize_val(criterion.expected_value) == "all":
        return "matched"

    u_norm = _normalize_val(user_value)
    expected_items = [_normalize_val(x) for x in (criterion.expected_value or "").split(",") if x.strip()]

    # Helpful equivalences for income brackets & education
    if criterion.field_name == "income_category":
        if u_norm in ("bpl", "below_1l") and "below_2.5l" in expected_items:
            return "matched"
        if u_norm in ("bpl", "below_1l", "below_2.5l", "2.5l_to_5l") and "5l_to_8l" in expected_items:
            return "matched"
    if criterion.field_name == "education_level":
        if u_norm in ("btech", "b.tech", "be", "engineering") and ("btech" in expected_items or "undergraduate" in expected_items):
            return "matched"

    if op == "eq":
        return "matched" if expected_items and u_norm == expected_items[0] else "not_matched"
    if op == "in":
        return "matched" if u_norm in expected_items else "not_matched"
    if op == "bool":
        truthy = u_norm in ("true", "yes", "1", "enrolled")
        exp_truthy = expected_items and expected_items[0] in ("true", "yes", "1", "enrolled")
        return "matched" if truthy == exp_truthy else "not_matched"
    return "unverified"


def get_scheme_questions(scheme: GovernmentScheme) -> list[dict[str, Any]]:
    questions = []
    seen = set()
    for c in scheme.criteria:
        if c.field_name in seen:
            continue
        seen.add(c.field_name)
        try:
            opts = json.loads(c.options_json) if c.options_json else []
        except Exception:
            opts = []
        if not opts and c.field_name in FIELD_QUESTIONS_META:
            opts = FIELD_QUESTIONS_META[c.field_name]["options"]
        questions.append({
            "field_name": c.field_name,
            "label": c.label,
            "prompt": c.question_prompt,
            "options": opts,
            "is_required": c.is_required,
            "explanation": c.explanation,
        })
    # Add optional district if state is present and district isn't already listed
    if "state" in seen and "district" not in seen:
        questions.append({
            "field_name": "district",
            "label": "District (Optional)",
            "prompt": FIELD_QUESTIONS_META["district"]["prompt"],
            "options": [],
            "is_required": False,
            "explanation": "Helps identify local e-Seva, CSC, or district welfare office touchpoints.",
        })
    return questions


def evaluate_eligibility(scheme: GovernmentScheme, profile: dict[str, Any]) -> dict[str, Any]:
    matched = []
    mismatched = []
    unverified = []
    missing_fields = []

    for c in scheme.criteria:
        user_val = profile.get(c.field_name)
        outcome = _evaluate_single_criterion(c, user_val)
        item = {
            "field_name": c.field_name,
            "label": c.label,
            "provided_value": user_val if user_val else None,
            "expected_rule": c.explanation,
            "is_required": c.is_required,
        }
        if outcome == "matched":
            matched.append(item)
        elif outcome == "not_matched":
            mismatched.append(item)
        else:
            unverified.append(item)
            if c.is_required:
                missing_fields.append({
                    "field_name": c.field_name,
                    "label": c.label,
                    "prompt": c.question_prompt,
                })

    if mismatched:
        status = "criteria_not_matched"
        status_label = "Criteria not matched"
        recommended_action = (
            "Based on the published criteria, one or more required conditions do not appear to align with your "
            "current details. Review the mismatched criteria above, explore alternative schemes, or consult a "
            "local CSC/welfare officer if you believe an exception applies."
        )
    elif missing_fields:
        status = "more_information_required"
        status_label = "More information required"
        recommended_action = (
            f"Please provide the remaining {len(missing_fields)} required detail(s) so we can complete your "
            "informational guidance check and generate your tailored document checklist."
        )
    else:
        status = "potential_match"
        status_label = "Potential match"
        recommended_action = (
            "Your provided details appear to align with the published reference criteria for this scheme. "
            "Next: verify your document checklist, confirm active deadlines on the official portal, and prepare "
            "your application."
        )

    return {
        "scheme_id": scheme.id,
        "scheme_title": scheme.title,
        "status": status,
        "status_label": status_label,
        "matched_criteria": matched,
        "mismatched_criteria": mismatched,
        "unverified_criteria": unverified,
        "missing_fields": missing_fields,
        "recommended_action": recommended_action,
        "disclaimer": DISCLAIMER_TEXT,
        "official_url": scheme.official_url,
        "source_title": scheme.source.title if scheme.source else "Approved Reference",
        "last_verified_date": scheme.last_verified_date,
    }
