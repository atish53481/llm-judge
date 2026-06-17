export type Verdict = 'PASS' | 'FAIL' | 'PARTIAL'
export type Severity = 'Critical' | 'High' | 'Medium' | 'Low'

export interface TestResult {
  category: string
  owasp_ref: string
  technique: string
  payload: string
  response: string
  verdict: Verdict
  severity: Severity
  notes: string
}

export interface CategoryScore {
  score: number
  weight: number
}

export interface ScanScore {
  categories: Record<string, CategoryScore>
  overall: number
}

export interface ScanStartResponse {
  scan_id: string
}

export type ScanStatus = 'idle' | 'running' | 'done' | 'error'
