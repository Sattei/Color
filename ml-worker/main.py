from pathlib import Path

from fastapi import FastAPI, File, Form, UploadFile

from services.clip_engine import score_reference_alignment
from services.color_engine import derive_grade_recipe
from services.lut_baker import bake_cube_lut
from services.scene_detect import detect_scenes


app = FastAPI(title="COLOR ML Worker", version="0.1.0")


@app.get("/health")
def health() -> dict:
    return {"service": "ml-worker", "status": "ok"}


@app.post("/analyze")
async def analyze_video(
    video: UploadFile = File(...),
    preset: str = Form("balanced"),
    preset_weight: float = Form(0.5),
    style_strength: float = Form(0.5),
) -> dict:
    data_dir = Path("/data")
    data_dir.mkdir(parents=True, exist_ok=True)
    video_path = data_dir / video.filename
    video_path.write_bytes(await video.read())

    scenes = detect_scenes(video_path)
    clip_summary = score_reference_alignment(scenes, None)
    recipe = derive_grade_recipe(
        preset=preset,
        preset_weight=preset_weight,
        style_strength=style_strength,
        clip_summary=clip_summary,
    )
    lut_results = bake_cube_lut(scenes, recipe, data_dir)

    return {
        "video_path": str(video_path),
        "scene_count": len(scenes),
        "grade_recipe": recipe,
        "lut_results": lut_results,
    }
