from __future__ import annotations
from datetime import date
import re

ENGINE_VERSION = "numerology-1.5.0"
CHALDEAN = {
    **{c: 1 for c in "AIJQY"}, **{c: 2 for c in "BKR"},
    **{c: 3 for c in "CGLS"}, **{c: 4 for c in "DMT"},
    **{c: 5 for c in "EHNX"}, **{c: 6 for c in "UVW"},
    **{c: 7 for c in "OZ"}, **{c: 8 for c in "FP"},
}
PYTHAGOREAN = {chr(65 + i): i % 9 + 1 for i in range(26)}
LO_SHU_LAYOUT = ((4, 9, 2), (3, 5, 7), (8, 1, 6))


def digit_sum(n: int) -> int:
    if n < 0:
        n = abs(n)
    while n > 9:
        n = sum(int(x) for x in str(n))
    return n


def _letters(name: str) -> list[str]:
    if not isinstance(name, str):
        raise ValueError("Name must be text")
    letters = re.findall(r"[A-Za-z]", name.upper())
    if not letters:
        raise ValueError("Name must contain at least one English letter")
    return letters


def _name_number(name: str, mapping: dict[str, int], system: str) -> dict:
    letters = _letters(name)
    values = [mapping[c] for c in letters]
    compound = sum(values)
    return {"system": system, "compound_number": compound,
            "root_number": digit_sum(compound), "letter_values": values,
            "letters_used": letters}


def chaldean_name_number(name: str) -> dict:
    return _name_number(name, CHALDEAN, "CHALDEAN")


def pythagorean_name_number(name: str) -> dict:
    return _name_number(name, PYTHAGOREAN, "PYTHAGOREAN")


def name_analysis(name: str) -> dict:
    return {"name": name, "chaldean": chaldean_name_number(name),
            "pythagorean": pythagorean_name_number(name),
            "note": "Numerological interpretations are tradition-based, not scientifically validated predictions."}


def compare_names(names: list[str]) -> list[dict]:
    if not 1 <= len(names) <= 20:
        raise ValueError("Provide between 1 and 20 names")
    output = []
    for name in names:
        item = name_analysis(name)
        item["comparison_key"] = (item["chaldean"]["root_number"],
                                  item["chaldean"]["compound_number"])
        output.append(item)
    return output


def lo_shu_grid(birth_date: date) -> dict:
    raw = birth_date.strftime("%d%m%Y")
    counts = {str(i): raw.count(str(i)) for i in range(1, 10)}
    grid = [[{"number": n, "count": counts[str(n)]} for n in row]
            for row in LO_SHU_LAYOUT]
    missing = [n for n in range(1, 10) if counts[str(n)] == 0]
    repeated = {n: count for n, count in counts.items() if count > 1}
    arrows = []
    for line in LO_SHU_LAYOUT + tuple(tuple(LO_SHU_LAYOUT[r][c] for r in range(3)) for c in range(3)) + (
        (4, 5, 6), (2, 5, 8)):
        if all(counts[str(n)] > 0 for n in line):
            arrows.append({"numbers": list(line), "type": "complete"})
    return {"layout": grid, "counts": counts, "missing_numbers": missing,
            "repeated_numbers": repeated, "complete_lines": arrows,
            "method": "DOB digits in DDMMYYYY; zero excluded; standard Lo Shu layout."}


def birth_numbers(birth_date: date, reference_date: date | None = None) -> dict:
    digits = [int(x) for x in birth_date.strftime("%d%m%Y") if x.isdigit()]
    life_path_compound = sum(digits)
    day_compound = birth_date.day
    ref = reference_date or date.today()
    personal_year_compound = digit_sum(birth_date.day + birth_date.month + sum(int(x) for x in str(ref.year)))
    return {
        "birth_day_compound": day_compound,
        "birth_day_root": digit_sum(day_compound),
        "life_path_compound": life_path_compound,
        "life_path_root": digit_sum(life_path_compound),
        "personal_year": {"year": ref.year, "compound_number": personal_year_compound,
                           "root_number": digit_sum(personal_year_compound),
                           "method": "Day + month + digits of calendar year; calendar-year convention."},
        "lo_shu": lo_shu_grid(birth_date),
        "lo_shu_counts": lo_shu_grid(birth_date)["counts"],
        "engine_version": ENGINE_VERSION,
        "method": "Digit-sum reduction; birth date digits in DDMMYYYY; zero omitted from Lo Shu."
    }

# v1.6 interpretation and configurable reduction layer. These are cultural,
# tradition-based descriptions, not scientific findings or guaranteed outcomes.
ENGINE_VERSION = "numerology-1.6.0"
MASTER_NUMBERS = {11, 22, 33}
ROOT_INTERPRETATIONS = {
    1: {"keywords": ["initiative", "independence", "leadership"], "balanced": "Develop initiative while making room for collaboration.", "watchouts": "Avoid impatience or excessive self-reliance."},
    2: {"keywords": ["cooperation", "diplomacy", "sensitivity"], "balanced": "Use listening and partnership to build steady progress.", "watchouts": "Avoid indecision or over-dependence on approval."},
    3: {"keywords": ["expression", "creativity", "communication"], "balanced": "Channel ideas into consistent creative communication.", "watchouts": "Avoid scattered effort or unfinished projects."},
    4: {"keywords": ["structure", "discipline", "practicality"], "balanced": "Build reliable systems through patient, repeatable work.", "watchouts": "Avoid rigidity or resistance to change."},
    5: {"keywords": ["adaptability", "freedom", "curiosity"], "balanced": "Explore new options while maintaining useful routines.", "watchouts": "Avoid impulsive changes and lack of follow-through."},
    6: {"keywords": ["responsibility", "care", "harmony"], "balanced": "Support others while maintaining healthy boundaries.", "watchouts": "Avoid taking on every responsibility."},
    7: {"keywords": ["analysis", "introspection", "learning"], "balanced": "Use research and reflection to deepen understanding.", "watchouts": "Avoid isolation or excessive skepticism."},
    8: {"keywords": ["management", "ambition", "execution"], "balanced": "Pair ambition with ethical, disciplined management.", "watchouts": "Avoid measuring all progress only through status or money."},
    9: {"keywords": ["compassion", "completion", "broad perspective"], "balanced": "Apply experience in ways that benefit a wider community.", "watchouts": "Avoid overextension or difficulty letting go."},
}
COMPOUND_INTERPRETATIONS = {
    11: "Often treated in modern numerology as an intensified intuitive or inspirational theme.",
    13: "Traditionally associated in some schools with transformation through disciplined effort.",
    14: "Traditionally associated in some schools with change that benefits from moderation.",
    16: "Traditionally associated in some schools with reassessment, humility and rebuilding.",
    19: "Traditionally associated in some schools with self-reliance balanced by service.",
    22: "Often treated in modern numerology as a large-scale building or implementation theme.",
    23: "Often described in some Chaldean traditions as a supportive or protective compound.",
    24: "Often associated in some traditions with support, alliances and relationship-building.",
    32: "Often associated in some traditions with communication, influence and collaboration.",
    33: "Often treated in modern numerology as an intensified service or teaching theme.",
    41: "No single cross-school interpretation is standardized; preserve the compound for expert review.",
}


def reduce_number(value: int, preserve_master_numbers: bool = False) -> dict:
    if not isinstance(value, int) or value < 0:
        raise ValueError("Number must be a non-negative integer")
    compound = value
    steps = [value]
    while value > 9 and not (preserve_master_numbers and value in MASTER_NUMBERS):
        value = sum(int(ch) for ch in str(value))
        steps.append(value)
    return {"compound_number": compound, "root_number": value,
            "is_master_number": compound in MASTER_NUMBERS,
            "master_number_preserved": bool(preserve_master_numbers and compound in MASTER_NUMBERS),
            "reduction_steps": steps}


def interpret_number(compound_number: int, system: str = "CHALDEAN",
                     preserve_master_numbers: bool = False) -> dict:
    if system not in {"CHALDEAN", "PYTHAGOREAN"}:
        raise ValueError("system must be CHALDEAN or PYTHAGOREAN")
    reduced = reduce_number(compound_number, preserve_master_numbers)
    root = reduced["root_number"]
    if root not in ROOT_INTERPRETATIONS:
        # A preserved master number still receives the base digit theme as context.
        root = digit_sum(root)
    return {"system": system, **reduced,
            "root_interpretation": ROOT_INTERPRETATIONS[root],
            "compound_interpretation": COMPOUND_INTERPRETATIONS.get(
                compound_number, "No reviewed compound-specific entry is available; use the root theme only."),
            "interpretation_status": "TRADITION_BASED_NOT_SCIENTIFICALLY_VALIDATED"}


def detailed_name_analysis(name: str, preserve_master_numbers: bool = False) -> dict:
    base = name_analysis(name)
    for system_key in ("chaldean", "pythagorean"):
        item = base[system_key]
        item["interpretation"] = interpret_number(
            item["compound_number"], item["system"], preserve_master_numbers)
    base["engine_version"] = ENGINE_VERSION
    base["transliteration_policy"] = (
        "Only Latin letters are scored. For names written in Indic scripts, obtain and confirm a human-readable Latin transliteration before scoring; automatic transliteration is not silently guessed.")
    return base


def recommend_name_candidates(candidates: list[str], target_system: str = "CHALDEAN",
                              target_root: int | None = None,
                              target_compounds: list[int] | None = None,
                              preserve_master_numbers: bool = False) -> list[dict]:
    if not 1 <= len(candidates) <= 50:
        raise ValueError("Provide between 1 and 50 candidate names")
    if target_system not in {"CHALDEAN", "PYTHAGOREAN"}:
        raise ValueError("target_system must be CHALDEAN or PYTHAGOREAN")
    if target_root is not None and target_root not in range(1, 10):
        raise ValueError("target_root must be between 1 and 9")
    if target_compounds is not None and any(not isinstance(n, int) or n < 1 for n in target_compounds):
        raise ValueError("target_compounds must contain positive integers")
    results = []
    for candidate in candidates:
        analysis = detailed_name_analysis(candidate, preserve_master_numbers)
        score = analysis["chaldean"] if target_system == "CHALDEAN" else analysis["pythagorean"]
        matches = ((target_root is None or score["root_number"] == target_root) and
                   (target_compounds is None or score["compound_number"] in target_compounds))
        results.append({"name": candidate, "system": target_system,
                        "compound_number": score["compound_number"],
                        "root_number": score["root_number"],
                        "matches_requested_target": matches,
                        "analysis": score["interpretation"],
                        "note": "This ranks only against the numerological criteria supplied; it does not establish personal suitability or predict outcomes."})
    return sorted(results, key=lambda item: (not item["matches_requested_target"], item["compound_number"], item["name"].casefold()))


def validate_latin_transliteration(original_name: str, confirmed_latin_name: str) -> dict:
    """Keep script conversion explicit and user-confirmed until a vetted Indic transliterator is installed."""
    if not isinstance(original_name, str) or not original_name.strip():
        raise ValueError("original_name is required")
    letters = _letters(confirmed_latin_name)
    return {"original_name": original_name, "confirmed_latin_name": "".join(letters),
            "status": "USER_CONFIRMED_LATIN_TRANSLITERATION",
            "scoring": "Use confirmed_latin_name for numerology; retain original spelling for display."}
