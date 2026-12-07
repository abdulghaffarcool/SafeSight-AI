export interface DetectionItem {
  class_id: number
  class_name: string
  confidence: number
  bounding_box: number[]
}

export interface DetectionResponse {
  analysis_id: string
  original_filename: string
  image_width: number
  image_height: number
  detection_count: number
  potential_violation_count: number
  class_counts: Record<string, number>
  potential_violations: Record<string, number>
  detections: DetectionItem[]
  annotated_image_url: string
}

export interface HealthResponse {
  status: string
  model_loaded: boolean
}
