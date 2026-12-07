from pathlib import Path
from uuid import UUID, uuid4

import cv2
import numpy as np
from fastapi import APIRouter, File, HTTPException, Request, UploadFile
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import FileResponse

from app.core.config import settings
from app.schemas.detection import DetectionResponse


router = APIRouter(prefix="/detection", tags=["Detection"])

ALLOWED_FORMATS = {
    "jpeg": ".jpg",
    "png": ".png",
    "webp": ".webp",
}


def get_image_format(contents: bytes) -> str | None:
    if contents.startswith(b"\xff\xd8\xff"):
        return "jpeg"

    if contents.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"

    if (
        contents.startswith(b"RIFF")
        and contents[8:12] == b"WEBP"
    ):
        return "webp"

    return None


@router.post("/analyze", response_model=DetectionResponse)
async def analyze_image(
    request: Request,
    file: UploadFile = File(...),
):
    contents = await file.read(settings.max_upload_size + 1)

    if not contents:
        raise HTTPException(status_code=400, detail="Empty image file.")

    if len(contents) > settings.max_upload_size:
        raise HTTPException(
            status_code=413,
            detail="Image exceeds the 10 MB upload limit.",
        )

    image_format = get_image_format(contents)

    if image_format is None:
        raise HTTPException(
            status_code=415,
            detail="Only JPEG, PNG, and WebP images are supported.",
        )

    decoded_image = cv2.imdecode(
        np.frombuffer(contents, dtype=np.uint8),
        cv2.IMREAD_COLOR,
    )

    if decoded_image is None:
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is not a valid image.",
        )

    analysis_id = str(uuid4())

    upload_path = (
        settings.upload_dir
        / f"{analysis_id}{ALLOWED_FORMATS[image_format]}"
    )

    output_path = settings.result_dir / f"{analysis_id}.jpg"

    original_filename = (
        (file.filename or "uploaded-image")
        .replace("\\", "/")
        .rsplit("/", 1)[-1]
    )

    upload_path.write_bytes(contents)

    detector = getattr(request.app.state, "detector", None)

    if detector is None:
        upload_path.unlink(missing_ok=True)
        raise HTTPException(
            status_code=503,
            detail="Detection model is not available.",
        )

    try:
        result = await run_in_threadpool(
            detector.detect,
            str(upload_path),
            str(output_path),
        )
    except Exception:
        upload_path.unlink(missing_ok=True)
        output_path.unlink(missing_ok=True)
        raise HTTPException(
            status_code=500,
            detail="Image analysis failed.",
        )

    return DetectionResponse(
        analysis_id=analysis_id,
        original_filename=original_filename,
        image_width=result["image_width"],
        image_height=result["image_height"],
        detection_count=result["detection_count"],
        potential_violation_count=result["potential_violation_count"],
        class_counts=result["class_counts"],
        potential_violations=result["potential_violations"],
        detections=result["detections"],
        annotated_image_url=f"/api/detection/{analysis_id}/image",
    )


@router.get("/{analysis_id}/image")
def get_annotated_image(analysis_id: str):
    try:
        validated_id = str(UUID(analysis_id))
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid analysis ID.",
        )

    image_path = settings.result_dir / f"{validated_id}.jpg"

    if not image_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Annotated image not found.",
        )

    return FileResponse(
        path=image_path,
        media_type="image/jpeg",
        filename=f"{validated_id}-annotated.jpg",
    )
