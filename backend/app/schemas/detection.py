from pydantic import BaseModel, Field


class DetectionItem(BaseModel):
    class_id: int
    class_name: str
    confidence: float = Field(ge=0, le=1)
    bounding_box: list[float] = Field(min_length=4, max_length=4)


class DetectionResponse(BaseModel):
    analysis_id: str
    original_filename: str
    image_width: int = Field(gt=0)
    image_height: int = Field(gt=0)
    detection_count: int = Field(ge=0)
    potential_violation_count: int = Field(ge=0)
    class_counts: dict[str, int]
    potential_violations: dict[str, int]
    detections: list[DetectionItem]
    annotated_image_url: str


class HealthResponse(BaseModel):
    status: str
    model_loaded: bool
