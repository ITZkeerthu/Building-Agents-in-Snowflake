"""Consistency checks for theme definitions (theme_config.py and themes.json)."""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from theme_config import THEMES, is_valid_themes  # noqa: E402

THEMES_JSON = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "themes.json")
HEX = re.compile(r"^#(?:[0-9A-Fa-f]{3}|[0-9A-Fa-f]{6})$")


def _load_json():
    with open(THEMES_JSON) as f:
        return json.load(f)


def _assert_valid(themes):
    reference = set(next(iter(themes.values())))
    for name, theme in themes.items():
        assert set(theme) == reference, f"{name} has inconsistent keys"
        for key, value in theme.items():
            assert value == "transparent" or HEX.match(value), f"{name}.{key}={value!r} is not a color"


def test_default_themes_valid():
    assert THEMES
    _assert_valid(THEMES)


def test_themes_json_valid():
    _assert_valid(_load_json())


def test_json_keys_match_defaults():
    default_keys = set(next(iter(THEMES.values())))
    for name, theme in _load_json().items():
        assert set(theme) == default_keys, f"{name} keys differ from theme_config.py"


def test_is_valid_themes_accepts_defaults_and_json():
    assert is_valid_themes(THEMES)
    assert is_valid_themes(_load_json())


def test_is_valid_themes_rejects_bad_input():
    import copy
    name = next(iter(THEMES))
    missing = copy.deepcopy(THEMES)
    del missing[name]["accent_primary"]
    badcolor = copy.deepcopy(THEMES)
    badcolor[name]["app_background"] = "red"
    nonstr = copy.deepcopy(THEMES)
    nonstr[name]["app_background"] = 5
    for bad in (None, [], {}, {"x": "y"}, {"x": {}}, missing, badcolor, nonstr):
        assert not is_valid_themes(bad)
