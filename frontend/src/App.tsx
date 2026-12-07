import { useEffect, useRef, useState } from 'react'
import {
  analyzeImage,
  checkHealth,
  getAnnotatedImageUrl,
} from './services/detectionService'
import type { DetectionResponse } from './types/detection'
import './App.css'

const MAX_FILE_SIZE = 10 * 1024 * 1024
const ACCEPTED_TYPES = ['image/jpeg', 'image/png', 'image/webp']

const VIOLATION_LABELS: Record<string, string> = {
  no_helmet: 'Missing Helmet',
  no_goggle: 'Missing Goggles',
  no_gloves: 'Missing Gloves',
  no_boots: 'Missing Safety Boots',
  no_vest: 'Missing Safety Vest',
}

function App() {
  const fileInputRef = useRef<HTMLInputElement>(null)

  const [selectedFile, setSelectedFile] = useState<File | null>(null)
  const [previewUrl, setPreviewUrl] = useState<string | null>(null)
  const [result, setResult] = useState<DetectionResponse | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [apiStatus, setApiStatus] = useState<'checking' | 'online' | 'offline'>('checking')

  useEffect(() => {
    let active = true

    const verifyApi = async () => {
      try {
        const health = await checkHealth()

        if (active) {
          setApiStatus(health.model_loaded ? 'online' : 'offline')
        }
      } catch {
        if (active) setApiStatus('offline')
      }
    }

    void verifyApi()

    return () => {
      active = false
    }
  }, [])

  useEffect(() => {
    return () => {
      if (previewUrl) URL.revokeObjectURL(previewUrl)
    }
  }, [previewUrl])

  const handleFile = (file?: File) => {
    if (!file) return

    setError('')
    setResult(null)

    if (!ACCEPTED_TYPES.includes(file.type)) {
      setError('Please select a JPEG, PNG, or WebP image.')
      return
    }

    if (file.size > MAX_FILE_SIZE) {
      setError('Image size must not exceed 10 MB.')
      return
    }

    setSelectedFile(file)
    setPreviewUrl(URL.createObjectURL(file))
  }

  const handleAnalyze = async () => {
    if (!selectedFile) return

    setLoading(true)
    setError('')
    setResult(null)

    try {
      const response = await analyzeImage(selectedFile)
      setResult(response)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Analysis failed.')
    } finally {
      setLoading(false)
    }
  }

  const handleReset = () => {
    setSelectedFile(null)
    setPreviewUrl(null)
    setResult(null)
    setError('')

    if (fileInputRef.current) {
      fileInputRef.current.value = ''
    }
  }

  const handleDrop = (event: React.DragEvent<HTMLDivElement>) => {
    event.preventDefault()
    handleFile(event.dataTransfer.files[0])
  }

  const violations = result?.potential_violations ?? {}

  return (
    <div className="app-shell">
      <header className="topbar">
        <a className="brand" href="/">
          <div className="brand-icon">S</div>
          <div>
            <span className="brand-name">SafeSight AI</span>
            <span className="brand-caption">WORKPLACE SAFETY INTELLIGENCE</span>
          </div>
        </a>

        <div className="connection-status">
          <span className={`status-dot ${apiStatus}`} />
          {apiStatus === 'online'
            ? 'AI Engine Online'
            : apiStatus === 'offline'
              ? 'AI Engine Offline'
              : 'Connecting...'}
        </div>
      </header>

      <main className="main-content">
        <section className="page-heading">
          <div>
            <div className="eyebrow">COMPUTER VISION · PPE MONITORING</div>
            <h1>Workplace Safety Analysis</h1>
            <p>
              Upload a workplace image to detect personal protective equipment
              and identify potential safety violations.
            </p>
          </div>
          <div className="model-chip">
            <span className="model-indicator" />
            YOLO26n · 12 Classes
          </div>
        </section>

        <section className="workspace">
          <div className="panel upload-panel">
            <div className="panel-heading">
              <div>
                <h2>Image Analysis</h2>
                <p>Upload an image for PPE detection</p>
              </div>
              {selectedFile && (
                <button className="text-button" onClick={handleReset}>
                  Clear
                </button>
              )}
            </div>

            {!selectedFile ? (
              <div
                className="upload-zone"
                onDragOver={(event) => event.preventDefault()}
                onDrop={handleDrop}
                onClick={() => fileInputRef.current?.click()}
                role="button"
                tabIndex={0}
                onKeyDown={(event) => {
                  if (event.key === 'Enter' || event.key === ' ') {
                    event.preventDefault()
                    fileInputRef.current?.click()
                  }
                }}
              >
                <input
                  ref={fileInputRef}
                  type="file"
                  accept="image/jpeg,image/png,image/webp"
                  hidden
                  onChange={(event) => handleFile(event.target.files?.[0])}
                />
                <div className="upload-icon">↑</div>
                <h3>Drop your image here</h3>
                <p>or click to browse files</p>
                <span className="upload-hint">
                  JPEG, PNG or WebP · Maximum 10 MB
                </span>
              </div>
            ) : (
              <div className="preview-container">
                {previewUrl && (
                  <img
                    src={previewUrl}
                    alt="Selected image preview"
                    className="preview-image"
                  />
                )}
                <div className="file-details">
                  <div>
                    <strong>{selectedFile.name}</strong>
                    <span>
                      {(selectedFile.size / (1024 * 1024)).toFixed(2)} MB
                    </span>
                  </div>
                  <button
                    className="text-button"
                    onClick={() => fileInputRef.current?.click()}
                  >
                    Change
                  </button>
                  <input
                    ref={fileInputRef}
                    type="file"
                    accept="image/jpeg,image/png,image/webp"
                    hidden
                    onChange={(event) => handleFile(event.target.files?.[0])}
                  />
                </div>
              </div>
            )}

            {error && <div className="error-message">{error}</div>}

            <button
              className="analyze-button"
              disabled={!selectedFile || loading || apiStatus === 'offline'}
              onClick={() => void handleAnalyze()}
            >
              {loading ? (
                <>
                  <span className="spinner" />
                  Analyzing Image...
                </>
              ) : (
                <>Analyze Image <span>→</span></>
              )}
            </button>

            <div className="upload-footer">
              <span>🔒 Images processed by your local AI backend</span>
              <span>CPU compatible</span>
            </div>
          </div>

          <div className="panel results-panel">
            <div className="panel-heading">
              <div>
                <h2>Analysis Results</h2>
                <p>
                  {result
                    ? `Results for ${result.original_filename}`
                    : 'Detection results will appear here'}
                </p>
              </div>
              {result && <span className="result-badge">Analysis Complete</span>}
            </div>

            {!result ? (
              <div className="empty-results">
                <div className="empty-icon">◎</div>
                <h3>Ready for analysis</h3>
                <p>
                  Upload an image and run detection to see object counts,
                  potential PPE violations and annotated results.
                </p>
              </div>
            ) : (
              <>
                <div className="stats-grid">
                  <div className="stat-card">
                    <span>Total Detections</span>
                    <strong>{result.detection_count}</strong>
                    <small>Objects identified</small>
                  </div>
                  <div className="stat-card violation-stat">
                    <span>Potential Violations</span>
                    <strong>{result.potential_violation_count}</strong>
                    <small>Predicted missing PPE</small>
                  </div>
                </div>

                <div className="section-label">POTENTIAL PPE VIOLATIONS</div>

                <div className="violation-list">
                  {Object.entries(VIOLATION_LABELS).map(([key, label]) => (
                    <div className="violation-row" key={key}>
                      <span>{label}</span>
                      <strong className={violations[key] ? 'has-violation' : ''}>
                        {violations[key] ?? 0}
                      </strong>
                    </div>
                  ))}
                </div>

                <div className="section-label">ANNOTATED IMAGE</div>

                <div className="annotated-container">
                  <img
                    src={getAnnotatedImageUrl(result.annotated_image_url)}
                    alt="Image annotated with PPE detection results"
                  />
                </div>

                <div className="image-metadata">
                  <span>{result.image_width} × {result.image_height} pixels</span>
                  <span>Analysis ID: {result.analysis_id.slice(0, 8)}</span>
                </div>

                <div className="section-label">DETECTION DETAILS</div>

                <div className="detection-table-wrapper">
                  <table className="detection-table">
                    <thead>
                      <tr>
                        <th>Detected Class</th>
                        <th>Confidence</th>
                      </tr>
                    </thead>
                    <tbody>
                      {result.detections.map((detection, index) => (
                        <tr key={`${detection.class_id}-${index}`}>
                          <td>{detection.class_name}</td>
                          <td>
                            {(detection.confidence * 100).toFixed(1)}%
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </>
            )}
          </div>
        </section>

        <div className="disclaimer">
          <strong>Prototype notice:</strong> Predictions are model outputs,
          not verified safety violations. Results should not be used as the
          sole basis for workplace safety decisions.
        </div>
      </main>

      <footer className="footer">
        <span>SafeSight AI · Computer Vision PPE Detection</span>
        <span>Portfolio Project · AI-Powered Workplace Safety</span>
      </footer>
    </div>
  )
}

export default App
