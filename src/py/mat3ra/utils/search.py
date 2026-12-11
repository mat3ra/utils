import math
import re
from collections import Counter
from enum import IntEnum
from functools import reduce
from typing import Dict, List, Optional, Tuple, TypeVar

from mat3ra.periodic_table import PERIODIC_TABLE

T = TypeVar("T")

WORD_PATTERN = re.compile(r"[^\W_]+")
ELEMENT_COUNT_PATTERN = re.compile(rf"({'|'.join(sorted(PERIODIC_TABLE, key=len, reverse=True))})([1-9]\d*)?")


class MatchLevelEnum(IntEnum):
    SAME_COMPOSITION = 0
    CONTAINS_ELEMENTS = 1
    WHOLE_WORD = 2
    WORD_BEGINNING = 3
    NO_MATCH = 4


def find_by_key_or_regex(
    items: List[T],
    key: str,
    value: Optional[str] = None,
    value_regex: Optional[str] = None,
) -> Optional[T]:
    """
    Find an item in a list by exact key value match or regex pattern.

    Args:
        items: List of objects to search through
        key: Name of the attribute to search on
        value: Exact value to match (takes precedence if both value and value_regex provided)
        value_regex: Regex pattern to match against attribute values

    Returns:
        First matching item or None if no match found or no search criteria provided

    Raises:
        ValueError: If both value and value_regex are provided
    """
    if value is not None and value_regex is not None:
        raise ValueError("Cannot specify both 'value' and 'value_regex'. Please provide only one.")

    if value is not None:
        if not isinstance(value, str):
            value = str(value)
        value_lower = value.lower()
        for item in items:
            item_value = getattr(item, key, None)
            if item_value is not None and str(item_value).lower() == value_lower:
                return item
    elif value_regex is not None:
        if not isinstance(value_regex, str):
            value_regex = str(value_regex)
        pattern = re.compile(value_regex, re.IGNORECASE)
        for item in items:
            item_value = getattr(item, key, None)
            if item_value is not None and pattern.search(str(item_value)):
                return item
    return None


def _get_reduced_composition(formula: str) -> Dict[str, int]:
    """
    Returns the element counts of ``formula`` divided by their greatest common divisor ("H6C6" -> {"H": 1, "C": 1}),
    or an empty dict unless ``formula`` is element symbols with counts ("ni", "Tin" and "PBE" are not).
    """
    if not re.fullmatch(f"(?:{ELEMENT_COUNT_PATTERN.pattern})+", formula):
        return {}
    composition: Counter = Counter()
    for symbol, count in ELEMENT_COUNT_PATTERN.findall(formula):
        composition[symbol] += int(count or 1)
    divisor = reduce(math.gcd, composition.values())
    return {symbol: count // divisor for symbol, count in composition.items()}


def _get_formula_match_level(query_composition: Dict[str, int], composition: Dict[str, int]) -> MatchLevelEnum:
    """
    Returns SAME_COMPOSITION when the item has the query word's reduced composition, CONTAINS_ELEMENTS when it has all
    of its elements, else NO_MATCH.
    """
    if query_composition and query_composition == composition:
        return MatchLevelEnum.SAME_COMPOSITION
    if query_composition and query_composition.keys() <= composition.keys():
        return MatchLevelEnum.CONTAINS_ELEMENTS
    return MatchLevelEnum.NO_MATCH


def _get_name_word_match_level(query_word: str, name_word: str, is_case_sensitive: bool) -> MatchLevelEnum:
    """
    Returns WHOLE_WORD or WORD_BEGINNING for the name word. Letter case counts only when ``is_case_sensitive``: a formula
    query word on an item whose own formula parses ("Ni" finds "Nitride", not "nitrate").
    """
    if not is_case_sensitive:
        query_word, name_word = query_word.casefold(), name_word.casefold()
    if name_word == query_word:
        return MatchLevelEnum.WHOLE_WORD
    if name_word.startswith(query_word):
        return MatchLevelEnum.WORD_BEGINNING
    return MatchLevelEnum.NO_MATCH


def _get_sort_key(query_words: List[Tuple[str, Dict[str, int]]], material: dict) -> Tuple[int, int, int, str]:
    """
    Returns the level of the material's weakest query word match, the count of its name words no query word matches,
    the length of its name and the name.
    """
    composition = _get_reduced_composition(material.get("formula") or "")
    name_words = WORD_PATTERN.findall(material["name"])
    name_word_levels = [
        [
            _get_name_word_match_level(word, name_word, bool(query_composition and composition))
            for name_word in name_words
        ]
        for word, query_composition in query_words
    ]
    weakest_level = max(
        (
            min([_get_formula_match_level(query_composition, composition)] + levels)
            for (_, query_composition), levels in zip(query_words, name_word_levels)
        ),
        default=MatchLevelEnum.NO_MATCH,
    )
    unmatched_word_count = sum(
        all(level == MatchLevelEnum.NO_MATCH for level in levels) for levels in zip(*name_word_levels)
    )
    return weakest_level, unmatched_word_count, len(material["name"]), material["name"]


def rank_materials_by_query(query: str, materials: List[dict]) -> List[dict]:
    """
    Returns the materials (dicts with "name" and "formula") matching every word of ``query``, best match first.

    A query word that is a formula ("Ni", "HfO2", "C6H6") finds the same reduced composition first, then
    compositions containing all of its elements, then name words with its letter case ("Ni" finds "Nitride"); on items
    whose own formula does not parse (workflows; formula "", None or absent) it is a plain word. Any other word ("ni",
    "tin", "fcc") finds name words only, regardless of case. Name words match whole first, then by their beginning,
    never inside a word: "ni" finds "Nickel" and "nitrate", not "Platinum". Words are runs of letters and digits.

    A material ranks by its weakest query word, then by fewer name words left unmatched, then by shorter name,
    then alphabetically by name.
    """
    query_words = [(word, _get_reduced_composition(word)) for word in WORD_PATTERN.findall(query)]
    matches = [(_get_sort_key(query_words, material), material) for material in materials]
    return [
        material
        for sort_key, material in sorted(matches, key=lambda match: match[0])
        if sort_key[0] != MatchLevelEnum.NO_MATCH
    ]
