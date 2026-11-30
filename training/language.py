"""Lightweight English / Kiswahili detection with no extra dependencies.

Used by the dataset validator, the evaluator (language-consistency metric)
and as a fallback in serving when the request does not state a language.
It scores common function words; good enough for full sentences, not for
one-word messages (those return "unknown").
"""

import re

SWAHILI_WORDS = frozenset("""
na ya wa kwa ni la za cha vya kwenye katika kutoka hadi kama lakini au pia
je hii hiyo huo hizo hizi ile yangu wangu zangu yetu wetu yako wako zako
una nina ana tuna mna wana sina hana hakuna ndiyo hapana sawa tafadhali asante
karibu samahani bidhaa mzigo mizigo siku gharama bei usafirishaji timu
naweza unaweza tunaweza mnaweza nataka nahitaji tutakusaidia tunakusaidia
wapi gani ngapi lini kwa nini kuhusu baada kabla bado sasa tu zaidi
""".split())

ENGLISH_WORDS = frozenset("""
the a an and or but is are was were be been to of in on for with from at by
you your we our us it its this that these those can could will would should
please thank thanks yes no not do does did have has i my me how what when
where which why who shipping product products team cost price days
""".split())

_WORD = re.compile(r"[a-zA-Z']+")


def language_scores(text: str) -> dict[str, float]:
    words = [w.lower() for w in _WORD.findall(text)]
    if not words:
        return {"en": 0.0, "sw": 0.0}
    return {
        "en": sum(w in ENGLISH_WORDS for w in words) / len(words),
        "sw": sum(w in SWAHILI_WORDS for w in words) / len(words),
    }


def detect_language(text: str, min_words: int = 3, margin: float = 0.05) -> str:
    """Return "en", "sw" or "unknown"."""
    if len(_WORD.findall(text)) < min_words:
        return "unknown"
    scores = language_scores(text)
    if abs(scores["en"] - scores["sw"]) < margin:
        return "unknown"
    return "en" if scores["en"] > scores["sw"] else "sw"
