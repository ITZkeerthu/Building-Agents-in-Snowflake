# theme_config.py
# Change any color hex code here, save the file, and the Streamlit app will instantly hot-reload.
# Each theme is 100% isolated. Modifying one theme will NEVER affect the others.

THEMES = {
    "Midnight Dark": {
        "app_background": "#0B0F19",
        "sidebar_background": "#111827",
        "card_background": "#1F2937",
        "chat_input_bg": "#374151",
        
        "text_primary": "#F9FAFB",
        "text_secondary": "#9CA3AF",
        "sidebar_text": "#F9FAFB",
        "chat_input_text": "#F9FAFB",
        
        "accent_primary": "#F97316",
        "accent_secondary": "#3B82F6",
        "button_primary_bg": "#F97316",
        "button_primary_text": "#FFFFFF",
        "button_secondary_bg": "transparent",
        "button_secondary_text": "#F9FAFB",
        
        "sidebar_border": "#4B5563",
        "card_border": "#4B5563",
        "chat_input_border": "#4B5563",
        "button_secondary_border": "#4B5563"
    },
    
    "Clean Light": {
        "app_background": "#F8FAFC",
        "sidebar_background": "#111827",
        "card_background": "#FFFFFF",
        "chat_input_bg": "#6F7276",
        
        "text_primary": "#0F172A",
        "text_secondary": "#060709",
        "sidebar_text": "#F9FAFB",
        "chat_input_text": "#F9FAFB",
        
        "accent_primary": "#3B82F6",
        "accent_secondary": "#10B981",
        "button_primary_bg": "#3B82F6",
        "button_primary_text": "#FFFFFF",
        "button_secondary_bg": "#1E293B",
        "button_secondary_text": "#F9FAFB",
        
        "sidebar_border": "#1E293B",
        "card_border": "#14191F",
        "chat_input_border": "#334155",
        "button_secondary_border": "#334155"
    },
    
    "Cyberpunk": {
        "app_background": "#09090B",
        "sidebar_background": "#050505",
        "card_background": "#18181B",
        "chat_input_bg": "#27272A",
        
        "text_primary": "#4ADE80",
        "text_secondary": "#A3E635",
        "sidebar_text": "#4ADE80",
        "chat_input_text": "#4ADE80",
        
        "accent_primary": "#D946EF",
        "accent_secondary": "#22D3EE",
        "button_primary_bg": "#D946EF",
        "button_primary_text": "#FFFFFF",
        "button_secondary_bg": "#18181B",
        "button_secondary_text": "#4ADE80",
        
        "sidebar_border": "#D946EF",
        "card_border": "#D946EF",
        "chat_input_border": "#D946EF",
        "button_secondary_border": "#D946EF"
    }
}


import copy as _copy
import json as _json
import os as _os
import re as _re

_COLOR = _re.compile(r"^#(?:[0-9A-Fa-f]{3}|[0-9A-Fa-f]{6})$")


def invalid_color_keys(theme):
    """Return the keys of ``theme`` whose value is not a hex color or
    'transparent'. Used by the live theme editor to reject bad input before it
    is saved (a single bad value would make load_themes discard every edit)."""
    return [
        key for key, value in theme.items()
        if not isinstance(value, str)
        or not (value == "transparent" or _COLOR.match(value))
    ]


def is_valid_themes(themes):
    """True if ``themes`` is a non-empty dict of themes that all define exactly
    the same color keys as the built-in defaults, with hex or 'transparent'
    values. Used to reject a hand-edited/corrupt themes.json before the CSS
    engine does ``t[key]`` lookups on it."""
    if not isinstance(themes, dict) or not themes:
        return False
    required = set(next(iter(THEMES.values())))
    for theme in themes.values():
        if not isinstance(theme, dict) or set(theme) != required:
            return False
        if invalid_color_keys(theme):
            return False
    return True


def load_themes(path):
    """Load themes from the JSON file at ``path``; fall back to the built-in
    defaults if it is missing, unreadable, not valid JSON or fails validation."""
    try:
        with open(path, 'r') as f:
            themes = _json.load(f)
        if is_valid_themes(themes):
            return themes
    except (OSError, ValueError):
        pass
    # Return a copy: the app edits the dict in place, which must not alter the built-in defaults.
    return _copy.deepcopy(THEMES)


def save_themes(themes, path):
    """Write themes atomically so a crash cannot leave a truncated file."""
    tmp_path = path + '.tmp'
    try:
        with open(tmp_path, 'w') as f:
            _json.dump(themes, f, indent=4)
        _os.replace(tmp_path, path)
    except BaseException:
        # Don't leave a half-written temp file behind; the original is untouched.
        try:
            _os.remove(tmp_path)
        except OSError:
            pass
        raise
