
"""Rule-based ambiguity detection for software requirements."""

import re

import spacy


nlp = spacy.load("en_core_web_sm")


VAGUE_TERMS = {
    "quickly": "does not define a measurable response time",
    "rapidly": "does not define a measurable response time",
    "promptly": "does not specify a measurable time limit",
    "properly": "does not define the expected correct behavior",
    "efficiently": "does not specify a measurable efficiency target",
    "effectively": "does not define how effectiveness will be measured",
    "adequate": "does not define what level is considered sufficient",
    "appropriate": "does not define the conditions for an acceptable choice",
    "reasonable": "does not establish a measurable acceptance criterion",
    "sufficient": "does not specify the required amount or level",
    "regularly": "does not specify a measurable frequency",
    "periodically": "does not specify the interval between occurrences",
    "fast": "does not define a measurable performance target",
    "easy": "does not define measurable usability criteria",
    "user-friendly": "does not define measurable usability criteria",
    "seamlessly": "does not explain the expected behavior or measurable outcome",
    "intuitive": "does not define how usability will be evaluated",
    "soon": "does not specify a definite time limit",
    "often": "does not specify how frequently the action occurs",
    "frequently": "does not define a measurable frequency",
    "usually": "does not define how often the behavior is expected",
    "normally": "does not define the conditions considered normal",
    "sometimes": "does not specify when or how frequently the action occurs",
    "several": "does not specify an exact number",
    "many": "does not define a measurable quantity",
    "few": "does not specify an exact quantity",
    "large": "does not define a measurable size or threshold",
    "small": "does not define a measurable size or threshold",
    "simple": "does not define what makes the operation simple",
    "securely": "does not specify measurable security requirements",
    "reliably": "does not define a measurable reliability target",
}

VAGUE_PHRASES = {
    "as soon as possible": "does not specify a definite time limit",
    "in a timely manner": "does not define a measurable time limit",
    "when appropriate": "does not define the conditions for taking action",
    "where necessary": "does not define when the action is necessary",
    "as required": "does not identify the conditions that trigger the action",
    "from time to time": "does not specify how frequently the action occurs",
    "and so on": "does not identify the remaining expected items",
    "at regular intervals": "does not specify the exact interval",
    "within a short time": "does not define a measurable time limit",
    "whenever possible": "does not define the conditions under which the action is required",
    "if necessary": "does not specify the conditions that make the action necessary",
    "as often as needed": "does not define a measurable frequency",
    "minimal delay": "does not define an acceptable maximum delay",
    "user-friendly manner": "does not define measurable usability criteria",
}

WEAK_MODALS = {
    "should": "expresses a recommendation rather than a clearly mandatory requirement",
    "may": "expresses possibility or permission rather than a definite obligation",
    "might": "expresses uncertainty rather than a definite obligation",
    "could": "expresses possibility rather than a definite obligation",
    "can": "describes capability or possibility rather than a mandatory obligation",
}



def _find_vague_expressions(text: str, requirement_id: str) -> list[dict]:
    """Find predefined vague words and phrases."""
    findings = []

    expressions = [
        (phrase, "vague_phrase", explanation)
        for phrase, explanation in VAGUE_PHRASES.items()
    ] + [
        (term, "vague_term", explanation)
        for term, explanation in VAGUE_TERMS.items()
    ]

    for expression, category, explanation in expressions:
        pattern = re.compile(
            rf"(?<!\w){re.escape(expression)}(?!\w)",
            re.IGNORECASE
        )

        for match in pattern.finditer(text):
            findings.append({
                "requirement_id": requirement_id,
                "issue_type": "ambiguity",
                "category": category,
                "matched_text": match.group(),
                "explanation": (
                    f"The expression '{match.group()}' is vague because it "
                    f"{explanation}."
                )
            })

    return findings


def _find_weak_modals(text: str, requirement_id: str) -> list[dict]:
    """Find weak modal verbs using spaCy linguistic analysis."""
    findings = []
    doc = nlp(text)

    for token in doc:
        modal = token.text.lower()

        if token.pos_ == "AUX" and modal in WEAK_MODALS:
            findings.append({
                "requirement_id": requirement_id,
                "issue_type": "ambiguity",
                "category": "weak_modal",
                "matched_text": token.text,
                "explanation": (
                    f"The modal verb '{token.text}' is weak because it "
                    f"{WEAK_MODALS[modal]}."
                )
            })

    return findings


def check_ambiguity(requirement_id: str, text: str) -> list[dict]:
    """
    Analyze one requirement and return its ambiguity findings.
    """
    if not text or not text.strip():
        return []

    findings = _find_vague_expressions(text, requirement_id)
    findings.extend(_find_weak_modals(text, requirement_id))

    return findings
