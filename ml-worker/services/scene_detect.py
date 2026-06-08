from __future__ import annotations

from pathlib import Path

import cv2


def detect_scenes(video_path: Path | str, sample_span: int = 120) -> list[dict]:
    path = Path(video_path)
    capture = cv2.VideoCapture(str(path))
    if not capture.isOpened():
        return []

    fps = capture.get(cv2.CAP_PROP_FPS) or 24.0
    total_frames = int(capture.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    if total_frames <= 0:
        capture.release()
        return []

    scenes: list[dict] = []
    scene_index = 0
    start_frame = 0

    while start_frame < total_frames:
        end_frame = min(start_frame + sample_span - 1, total_frames - 1)
        midpoint = start_frame + (end_frame - start_frame) // 2
        scenes.append(
            {
                "id": f"scene-{scene_index:04d}",
                "start_frame": start_frame,
                "end_frame": end_frame,
                "midpoint_frame": midpoint,
                "start_timecode": _frame_to_timecode(start_frame, fps),
                "end_timecode": _frame_to_timecode(end_frame, fps),
                "cluster_id": scene_index % 4,
            }
        )
        scene_index += 1
        start_frame = end_frame + 1

    capture.release()
    return scenes


def _frame_to_timecode(frame: int, fps: float) -> str:
    total_seconds = frame / fps
    hours = int(total_seconds // 3600)
    minutes = int((total_seconds % 3600) // 60)
    seconds = int(total_seconds % 60)
    remainder = int(round((total_seconds - int(total_seconds)) * fps))
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}:{remainder:02d}"
