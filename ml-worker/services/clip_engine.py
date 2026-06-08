from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path


def score_reference_alignment(
    scenes: Sequence[dict], ref_image_path: Path | str | None
) -> dict:
    ref_present = ref_image_path is not None and Path(ref_image_path).exists()
    scene_count = len(scenes)
    alignment_score = 0.72 if ref_present else 0.5

    return {
        "reference_attached": ref_present,
        "scene_count": scene_count,
        "alignment_score": alignment_score,
        "style_bias": "reference-driven" if ref_present else "preset-driven",
    }
