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


def _luminance(color):
    color = color.lstrip("#")
    if len(color) == 3:
        color = "".join(c * 2 for c in color)
    channels = [int(color[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def _contrast(a, b):
    hi, lo = sorted((_luminance(a), _luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


# (foreground, background) pairs used for body text; WCAG AA needs 4.5:1.
TEXT_PAIRS = [
    ("text_primary", "app_background"),
    ("text_primary", "card_background"),
    ("text_secondary", "app_background"),
    ("text_secondary", "card_background"),
    ("sidebar_text", "sidebar_background"),
    ("chat_input_text", "chat_input_bg"),
]


def test_body_text_has_readable_contrast():
    for source, themes in (("theme_config.py", THEMES), ("themes.json", _load_json())):
        for name, theme in themes.items():
            for fg, bg in TEXT_PAIRS:
                ratio = _contrast(theme[fg], theme[bg])
                assert ratio >= 4.5, f"{source} {name}: {fg} on {bg} is only {ratio:.2f}:1"


def test_load_themes_roundtrip_and_fallbacks(tmp_path):
    from theme_config import load_themes, save_themes

    path = str(tmp_path / "themes.json")
    # missing file -> defaults
    assert load_themes(path) == THEMES
    # save then load returns what was written, with no temp file left behind
    custom = {"Only": dict(next(iter(THEMES.values())))}
    save_themes(custom, path)
    assert load_themes(path) == custom
    assert not (tmp_path / "themes.json.tmp").exists()
    # truncated / corrupt JSON -> defaults
    (tmp_path / "themes.json").write_text('{"Only": {')
    assert load_themes(path) == THEMES
    # valid JSON but wrong shape (missing keys, bad colour) -> defaults
    (tmp_path / "themes.json").write_text(json.dumps({"Bad": {"app_background": "red"}}))
    assert load_themes(path) == THEMES
    (tmp_path / "themes.json").write_text("[]")
    assert load_themes(path) == THEMES


def test_is_valid_themes_rejects_non_theme_shapes():
    assert not is_valid_themes(None)
    assert not is_valid_themes({})
    assert not is_valid_themes({"x": "not a dict"})
    broken = dict(next(iter(THEMES.values())))
    broken["text_primary"] = "javascript:alert(1)"
    assert not is_valid_themes({"x": broken})


def test_invalid_color_keys():
    from theme_config import invalid_color_keys
    theme = dict(next(iter(THEMES.values())))
    assert invalid_color_keys(theme) == []
    theme["app_background"] = "red"
    theme["card_border"] = "#12345"
    theme["button_secondary_bg"] = "transparent"
    assert sorted(invalid_color_keys(theme)) == ["app_background", "card_border"]


def test_fallback_defaults_are_a_copy_so_edits_do_not_alter_builtins(tmp_path):
    from theme_config import load_themes

    loaded = load_themes(str(tmp_path / "missing.json"))
    assert loaded is not THEMES
    name = next(iter(loaded))
    original = THEMES[name]["app_background"]
    loaded[name]["app_background"] = "#123456"
    assert THEMES[name]["app_background"] == original


def test_failed_save_keeps_original_and_removes_temp_file(tmp_path):
    from theme_config import load_themes, save_themes

    path = str(tmp_path / "themes.json")
    good = {"Only": dict(next(iter(THEMES.values())))}
    save_themes(good, path)

    # an unserialisable value makes json.dump fail part-way through the write
    broken = {"Only": {**good["Only"], "app_background": object()}}
    try:
        save_themes(broken, path)
    except TypeError:
        pass
    else:
        raise AssertionError("expected save_themes to raise")

    assert load_themes(path) == good
    assert not (tmp_path / "themes.json.tmp").exists()


def test_save_into_missing_directory_raises_oserror(tmp_path):
    from theme_config import save_themes

    try:
        save_themes(THEMES, str(tmp_path / "nope" / "themes.json"))
    except OSError:
        pass
    else:
        raise AssertionError("expected OSError")
