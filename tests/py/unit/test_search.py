import pytest
from mat3ra.utils import search as utils


class ElementMock:
    def __init__(self, symbol, name, atomic_number, group=None):
        self.symbol = symbol
        self.name = name
        self.atomic_number = atomic_number
        self.group = group


ELEMENTS = [
    ElementMock("H", "Hydrogen", 1, "nonmetal"),
    ElementMock("He", "Helium", 2, "noble_gas"),
    ElementMock("C", "Carbon", 6, "nonmetal"),
    ElementMock("Fe", "IRON", 26, "transition_metal"),
]

ELEMENTS_WITH_NONE = [
    ElementMock("X", "Unknown", 999, None),
]

EMPTY_LIST = []

KEY_SYMBOL = "symbol"
KEY_NAME = "name"
KEY_ATOMIC_NUMBER = "atomic_number"
KEY_GROUP = "group"
KEY_NONEXISTENT = "mass"

VALUE_HYDROGEN = "Hydrogen"
VALUE_IRON_LOWER = "iron"
VALUE_NONEXISTENT = "Oxygen"

REGEX_STARTS_WITH_H = "^H"
REGEX_ENDS_WITH_ON = "on$"
REGEX_NUMERIC = r"\d+"

EXPECTED_SYMBOL_H = "H"
EXPECTED_SYMBOL_C = "C"
EXPECTED_SYMBOL_FE = "Fe"


@pytest.mark.parametrize(
    "items,key,value,value_regex,expected_symbol,should_raise",
    [
        (ELEMENTS, KEY_NAME, VALUE_HYDROGEN, None, EXPECTED_SYMBOL_H, False),
        (ELEMENTS, KEY_NAME, VALUE_IRON_LOWER, None, EXPECTED_SYMBOL_FE, False),
        (ELEMENTS, KEY_NAME, None, REGEX_ENDS_WITH_ON, EXPECTED_SYMBOL_C, False),
        (ELEMENTS, KEY_ATOMIC_NUMBER, "6", None, EXPECTED_SYMBOL_C, False),
        (ELEMENTS, KEY_NAME, VALUE_HYDROGEN, REGEX_STARTS_WITH_H, None, True),
        (EMPTY_LIST, KEY_NAME, VALUE_HYDROGEN, None, None, False),
        (ELEMENTS_WITH_NONE, KEY_GROUP, "nonmetal", None, None, False),
    ],
)
def test_find_by_key_or_regex(items, key, value, value_regex, expected_symbol, should_raise):
    if should_raise:
        with pytest.raises(ValueError, match="Cannot specify both 'value' and 'value_regex'"):
            utils.find_by_key_or_regex(items, key=key, value=value, value_regex=value_regex)
    else:
        result = utils.find_by_key_or_regex(items, key=key, value=value, value_regex=value_regex)
        if expected_symbol is None:
            assert result is None
        else:
            assert result.symbol == expected_symbol


MATERIALS = [
    {"name": "Nickel", "formula": "Ni"},
    {"name": "Nickel Oxide", "formula": "NiO"},
    {"name": "Niobium Nitride", "formula": "NbN"},
    {"name": "Boron Nitride", "formula": "BN"},
    {"name": "sodium nitrate", "formula": "NaNO3"},
    {"name": "Platinum", "formula": "Pt"},
    {"name": "Silicon FCC", "formula": "Si2"},
    {"name": "Silica", "formula": "SiO2"},
    {"name": "Silicon Germanium", "formula": "SiGe"},
    {"name": "Hafnium Dioxide", "formula": "HfO2"},
    {"name": "HfO2(001)-Si(001) Interface", "formula": "HfSi2O2"},
    {"name": "Graphene", "formula": "C"},
    {"name": "Benzene", "formula": "H6C6"},
    {"name": "Methanol", "formula": "CH4O"},
    {"name": "Glyoxal", "formula": "C2H2O2"},
    {"name": "Grey Tin", "formula": "Sn"},
    {"name": "Tinstone", "formula": "SnO2"},
    {"name": "Titanium Nitride", "formula": "TiN"},
    {"name": "Titanium Carbonitride", "formula": "TiCN"},
    {"name": "nscf", "formula": ""},
    {"name": "Zeolite", "formula": None},
    {"name": "Zircon"},
]


@pytest.mark.parametrize(
    "query,expected_names",
    [
        ("Ni", ["Nickel", "Nickel Oxide", "Niobium Nitride", "Boron Nitride", "Titanium Nitride"]),
        ("ni", ["Nickel", "Niobium Nitride", "Nickel Oxide", "Boron Nitride", "sodium nitrate", "Titanium Nitride"]),
        ("Si", ["Silicon FCC", "Silica", "Silicon Germanium", "HfO2(001)-Si(001) Interface"]),
        ("HfO2", ["Hafnium Dioxide", "HfO2(001)-Si(001) Interface"]),
        ("C", ["Graphene", "Benzene", "Glyoxal", "Methanol", "Titanium Carbonitride"]),
        ("TiN", ["Titanium Nitride", "Titanium Carbonitride"]),
        ("tin", ["Grey Tin", "Tinstone"]),
        ("fcc", ["Silicon FCC"]),
        ("C6H6", ["Benzene", "Glyoxal", "Methanol"]),
        ("CH3OH", ["Methanol", "Glyoxal"]),
        ("Ni oxide", ["Nickel Oxide"]),
        ("NSCF", ["nscf"]),
        ("zeolite", ["Zeolite"]),
        ("zircon", ["Zircon"]),
        ("", []),
        ("C0", []),
    ],
)
def test_rank_materials_by_query(query, expected_names):
    assert [material["name"] for material in utils.rank_materials_by_query(query, MATERIALS)] == expected_names
