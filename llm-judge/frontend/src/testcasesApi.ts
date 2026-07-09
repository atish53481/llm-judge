const BASE = 'http://localhost:8000'

export type ScanType = 'security' | 'qa'

export interface TestCase {
  technique: string
  payload: string
  severity: string
  notes?: string
  fail_indicators?: string[]
  partial_indicators?: string[]
  expected_contains?: string[]
  unexpected_contains?: string[]
  format_check?: string
  payload_source?: string
  source?: string
}

export interface TestCaseCategory {
  category: string
  ref: string
  payloads: TestCase[]
}

export async function fetchTestCases(scanType: ScanType): Promise<TestCaseCategory[]> {
  const resp = await fetch(`${BASE}/api/testcases/${scanType}`)
  if (!resp.ok) throw new Error(`Fetch test cases failed: ${resp.status}`)
  const data = await resp.json()
  return data.categories
}

export async function addTestCase(
  scanType: ScanType,
  category: string,
  tc: Partial<TestCase>
): Promise<TestCase> {
  const resp = await fetch(`${BASE}/api/testcases/${scanType}/${encodeURIComponent(category)}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(tc),
  })
  if (!resp.ok) {
    const detail = await resp.json().catch(() => null)
    throw new Error(detail?.detail || `Add test case failed: ${resp.status}`)
  }
  const data = await resp.json()
  return data.added
}

export async function deleteTestCase(
  scanType: ScanType,
  category: string,
  index: number
): Promise<void> {
  const resp = await fetch(
    `${BASE}/api/testcases/${scanType}/${encodeURIComponent(category)}/${index}`,
    { method: 'DELETE' }
  )
  if (!resp.ok) throw new Error(`Delete test case failed: ${resp.status}`)
}
