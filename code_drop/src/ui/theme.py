# Master Design System - CLUTCH CODE
# This file contains the authoritative design tokens for the game.
# All components MUST use these values.

COLORS = {
    # Rich deep purple-indigo game background
    "bg_top": "#2D1E6B",
    "bg_mid": "#221652",
    "bg_bottom": "#170E3A",
    
    # Tactile dark-slate game surfaces
    "surface_primary": "#262945",
    "surface_secondary": "#2E3254",
    "surface_card": "#2B2F4D",
    "surface_recessed": "#1B1E33",
    "surface_panel": "#232640",
    
    # Borders & lips
    "border_primary": "#3F456D",
    "border_secondary": "#161829",
    
    # Vibrant arcade accents
    "accent_primary": "#F59E0B",     # Warm gold/amber
    "accent_secondary": "#FBBF24",   # Bright gold
    "accent_purple": "#8B5CF6",      # Vibrant violet
    "accent_blue": "#3B82F6",        # Bright blue
    "glow_highlight": "#FDE68A",
    "hover_glow": "rgba(251,191,36,0.35)",
    
    # Status
    "success": "#22C55E",
    "warning": "#F59E0B",
    "danger": "#EF4444",
    
    # Text
    "text_primary": "#FFFFFF",
    "text_secondary": "#CBD5E1",
    "text_muted": "#94A3B8",
    "text_disabled": "#64748B",
}

# 8-point Spacing System
SPACING = {
    "small": 8,
    "medium": 16,
    "large": 24,
    "section": 40,
    "major_section": 64,
}

# Typography System
FONTS = {
    "title": "Orbitron-ExtraBold",
    "header": "Rajdhani-Bold",
    "body": "Inter-Regular",
    "button": "Inter-SemiBold",
    "label": "RobotoMono-Regular",
    "technical": "JetBrainsMono-Regular",
}

# Component Design Tokens
RADIUS = {
    "button_radius": 14,
    "card_radius": 14,
    "panel_radius": 18,
}
