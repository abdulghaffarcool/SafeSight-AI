import type { DetectionResponse, HealthResponse } from '../types/detection'

const API_BASE_URL = '/api'

export async function checkHealth(): Promise<HealthResponse> {
  const response = await fetch(`${API_BASE_URL}/health`)

  if (!response.ok) {
    throw new Error('Unable to connect to SafeSight AI API.')
  }

  return response.json() as Promise<HealthResponse>
}

export async function analyzeImage(
  file: File,
): Promise<DetectionResponse> {
  const formData = new FormData()
  formData.append('file', file)

  const response = await fetch(`${API_BASE_URL}/detection/analyze`, {
    method: 'POST',
    body: formData,
  })

  if (!response.ok) {
    const error = await response.json().catch(() => null)

    throw new Error(
      error?.detail ?? 'Image analysis failed. Please try again.',
    )
  }

  return response.json() as Promise<DetectionResponse>
}

export function getAnnotatedImageUrl(
  annotatedImageUrl: string,
): string {
  return annotatedImageUrl
}
