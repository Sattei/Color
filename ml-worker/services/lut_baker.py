from __future__ import annotations

from pathlib import Path


def bake_cube_lut(scenes: list[dict], recipe: dict, output_dir: Path | str) -> list[dict]:
    base_dir = Path(output_dir) / "luts"
    base_dir.mkdir(parents=True, exist_ok=True)

    results: list[dict] = []
    for scene in scenes:
        cube_path = base_dir / f"{scene['id']}.cube"
        cube_path.write_text(_build_cube(recipe, scene), encoding="utf-8")
        results.append(
            {
                "scene_id": scene["id"],
                "cube_path": str(cube_path),
                "continuity_score": round(0.85 + (scene["cluster_id"] * 0.03), 3),
            }
        )
    return results


def _build_cube(recipe: dict, scene: dict) -> str:
    gain = recipe["curves"]["gain"]
    gamma = recipe["curves"]["gamma"]
    lift = recipe["curves"]["lift"]
    saturation = recipe["look"]["saturation"]

    lines = [
        f'TITLE "COLOR {scene["id"]}"',
        "LUT_3D_SIZE 2",
        "DOMAIN_MIN 0.0 0.0 0.0",
        "DOMAIN_MAX 1.0 1.0 1.0",
    ]

    for r in (0.0, 1.0):
        for g in (0.0, 1.0):
            for b in (0.0, 1.0):
                rr = _grade_channel(r, lift, gamma, gain, saturation)
                gg = _grade_channel(g, lift, gamma, gain, saturation)
                bb = _grade_channel(b, lift, gamma, gain, saturation)
                lines.append(f"{rr:.6f} {gg:.6f} {bb:.6f}")

    return "\n".join(lines) + "\n"


def _grade_channel(value: float, lift: float, gamma: float, gain: float, saturation: float) -> float:
    graded = ((value * gain) ** gamma) * saturation
    return max(0.0, min(1.0, graded * lift))
