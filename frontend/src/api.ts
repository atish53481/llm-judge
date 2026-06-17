import type { TestResult, ScanScore, ScanStartResponse } from './types'

const BASE = 'http://localhost:8000'

export async function startScan(
  targetUrl: string,
  apiKey: string,
  categories: string[] | null = null
): Promise<ScanStartResponse> {
  const resp = await fetch(`${BASE}/api/scan/start`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ target_url: targetUrl, api_key: apiKey, categories }),
  })
  if (!resp.ok) throw new Error(`Start scan failed: ${resp.status}`)
  return resp.json()
}

export async function fetchCategories(): Promise<string[]> {
  const resp = await fetch(`${BASE}/api/categories`)
  if (!resp.ok) throw new Error(`Fetch categories failed: ${resp.status}`)
  const data = await resp.json()
  return data.categories
}

export function streamScan(
  scanId: string,
  onResult: (result: TestResult) => void,
  onComplete: (score: ScanScore) => void,
  onError: (err: Error) => void
): () => void {
  const es = new EventSource(`${BASE}/api/scan/${scanId}/stream`)

  es.addEventListener('TestResult', (e: MessageEvent) => {
    try {
      onResult(JSON.parse(e.data) as TestResult)
    } catch (_e) {
      onError(new Error('Failed to parse TestResult event'))
    }
  })

  es.addEventListener('ScanComplete', (e: MessageEvent) => {
    try {
      onComplete(JSON.parse(e.data) as ScanScore)
    } catch (_e) {
      onError(new Error('Failed to parse ScanComplete event'))
    }
    es.close()
  })

  es.onerror = () => {
    onError(new Error('SSE connection error'))
    es.close()
  }

  return () => es.close()
}

export function exportUrl(scanId: string, format: 'json' | 'html' | 'pdf'): string {
  return `${BASE}/api/scan/${scanId}/export?format=${format}`
}
