"""Rule-based atomicity detection using spaCy.

A requirement is atomic when it asks the system for one action. It is
reported as potentially non-atomic when any of these is true:
  1. It has two or more main verbs joined together ("save and email").
  2. It has more than one "shall" / "must" statement.
Verbs inside conditions ("when the user logs in and pays, ...") are not counted.
"""
from functools import lru_cache

import spacy

# Verbs that only introduce the real action: "shall allow the user to upload".
WRAPPER_VERBS = {"allow", "enable", "permit", "let", "provide", "support", "able"}
OBLIGATIONS = {"shall", "must"}
# The small spaCy model sometimes tags these as nouns ("record and email a report").
COMMON_ACTIONS = {
    "add", "archive", "calculate", "create", "delete", "display", "download",
    "email", "export", "generate", "log", "notify", "print", "save", "send",
    "store", "update", "upload", "validate", "verify", "edit", "search",
    "filter", "sort", "reset", "register", "view", "remove",
}
DETERMINERS = {"a", "an", "the", "all", "each", "its", "their", "his", "her"}


@lru_cache
def get_nlp():
    return spacy.load("en_core_web_sm")


def _action_heads(root):
    """The verb(s) that carry the requirement's actions."""
    able = any(c.lower_ == "able" for c in root.children)  # "shall be able to"
    if able or root.lemma_.lower() in WRAPPER_VERBS:
        inner = [t for t in root.subtree
                 if t.dep_ in ("xcomp", "ccomp", "acl", "relcl") and t.pos_ == "VERB"]
        if inner:
            return inner[:1]
    return [root]


def find_actions(text: str) -> list[str]:
    """Return the separate actions found in a requirement, in order."""
    doc = get_nlp()(text)
    actions = {}  # token position -> verb

    for sentence in doc.sents:
        pending = _action_heads(sentence.root)
        while pending:
            token = pending.pop()
            if token.pos_ in ("VERB", "AUX") or token.lower_ in COMMON_ACTIONS:
                if token.dep_ != "aux":
                    actions[token.i] = token.lemma_.lower()
            pending.extend(c for c in token.children
                           if c.dep_ == "conj" and c.pos_ == "VERB")

    # Fallback: "... and email a report" where "email" was not tagged as a verb.
    for token in doc[:-2]:
        if token.lower_ in ("and", "then"):
            word, following = doc[token.i + 1], doc[token.i + 2]
            if word.lower_ in COMMON_ACTIONS and following.lower_ in DETERMINERS and actions:
                if min(actions) < word.i:
                    actions[word.i] = word.lower_

    # Fallback for lists such as "add, edit, and delete users".
    for start in sorted(actions):
        i, joined = start + 1, False
        while i < len(doc):
            if doc[i].lower_ in (",", "and"):
                joined = True
            elif joined and doc[i].lower_ in COMMON_ACTIONS:
                actions[i], joined = doc[i].lower_, False
            else:
                break
            i += 1

    return [actions[i] for i in sorted(actions)]


def check_atomicity(requirement_id: str, text: str) -> list[dict]:
    """Return a list with one finding, or an empty list if the requirement is atomic."""
    text = text.strip()
    if not text:
        return []

    actions = find_actions(text)
    obligations = sum(1 for t in get_nlp()(text) if t.lower_ in OBLIGATIONS)

    if len(actions) > 1:
        explanation = (
            f"The requirement contains multiple actions ({', '.join(actions)}). "
            "Consider writing one requirement for each action."
        )
    elif obligations > 1:
        explanation = (
            "The requirement contains more than one 'shall/must' statement. "
            "Consider splitting it."
        )
    else:
        return []

    return [{
        "requirement_id": requirement_id,
        "issue_type": "atomicity",
        "explanation": explanation,
    }]
