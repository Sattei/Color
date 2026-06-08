from __future__ import annotations


def derive_grade_recipe(
    preset: str,
    preset_weight: float,
    style_strength: float,
    clip_summary: dict,
) -> dict:
    alignment = float(clip_summary.get("alignment_score", 0.5))
    warmth = _clamp(0.5 + (style_strength - 0.5) * 0.4)
    contrast = _clamp(0.45 + preset_weight * 0.4)
    saturation = _clamp(0.5 + alignment * 0.25)

    return {
        "preset": preset,
        "preset_weight": _clamp(preset_weight),
        "style_strength": _clamp(style_strength),
        "alignment_score": alignment,
        "curves": {
            "lift": round(0.92 - preset_weight * 0.08, 4),
            "gamma": round(1.0 + style_strength * 0.05, 4),
            "gain": round(1.02 + alignment * 0.08, 4),
        },
        "look": {
            "warmth": round(warmth, 4),
            "contrast": round(contrast, 4),
            "saturation": round(saturation, 4),
        },
    }


def _clamp(value: float, lower: float = 0.0, upper: float = 1.0) -> float:
    return max(lower, min(upper, value))
