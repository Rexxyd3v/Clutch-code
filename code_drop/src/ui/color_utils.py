"""
Shared color utility: converts hex and rgba strings to RGB tuples.
Single source of truth for all color parsing in the codebase.
"""

def hex_to_rgb(color_str: str) -> tuple:
    """Convert a hex (#rrggbb) or rgba(r,g,b,a) color string to an RGB tuple."""
    if not color_str:
        return (100, 100, 100)
    s = color_str.strip()
    if s.startswith("rgba"):
        # rgba(r, g, b, a) -> extract r, g, b (alpha is float, ignore it)
        inner = s[5:].rstrip(")")  # "r,g,b,a"
        parts = inner.split(",")
        return (int(parts[0].strip()), int(parts[1].strip()), int(float(parts[2].strip())))
    h = s.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))
