import { useState, useEffect, useRef } from 'react'
import type { TestResult, ScanScore, ScanStatus } from './types'
import { startScan, fetchCategories, streamScan } from './api'
import { startQaScan, fetchQaCategories, streamQaScan } from './qaApi'
import {
  TargetConfig,
  ScanControl,
  LiveProgress,
  Scorecard,
  TechniquePanel,
  ExportBar,
  TestCaseManager,
} from './components'

interface ScanState {
  results: TestResult[]
  setResults: React.Dispatch<React.SetStateAction<TestResult[]>>
  score: ScanScore | null
  setScore: React.Dispatch<React.SetStateAction<ScanScore | null>>
  status: ScanStatus
  setStatus: React.Dispatch<React.SetStateAction<ScanStatus>>
  scanId: string | null
  setScanId: React.Dispatch<React.SetStateAction<string | null>>
  error: string | null
  setError: React.Dispatch<React.SetStateAction<string | null>>
  stopRef: React.MutableRefObject<(() => void) | null>
}

function useScanState(): ScanState {
  const [results, setResults] = useState<TestResult[]>([])
  const [score, setScore] = useState<ScanScore | null>(null)
  const [status, setStatus] = useState<ScanStatus>('idle')
  const [scanId, setScanId] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)
  const stopRef = useRef<(() => void) | null>(null)
  return { results, setResults, score, setScore, status, setStatus, scanId, setScanId, error, setError, stopRef }
}

type StartFn = (url: string, key: string, cats: string[] | null) => Promise<{ scan_id: string }>
type StreamFn = (id: string, onR: (r: TestResult) => void, onC: (s: ScanScore) => void, onE: (e: Error) => void) => () => void

function makeHandleScan(state: ScanState, startFn: StartFn, streamFn: StreamFn, targetUrl: string, apiKey: string) {
  return async (selectedCategories: string[] | null) => {
    if (state.status === 'running') return
    state.setResults([])
    state.setScore(null)
    state.setError(null)
    state.setStatus('running')

    try {
      const { scan_id } = await startFn(targetUrl, apiKey, selectedCategories)
      state.setScanId(scan_id)

      const stop = streamFn(
        scan_id,
        (result) => state.setResults(prev => [...prev, result]),
        (finalScore) => { state.setScore(finalScore); state.setStatus('done') },
        (err) => { state.setError(err.message); state.setStatus('error') }
      )
      state.stopRef.current = stop
    } catch (err) {
      state.setError(err instanceof Error ? err.message : 'Scan failed')
      state.setStatus('error')
    }
  }
}

export default function App() {
  const [tab, setTab] = useState<'security' | 'qa'>('security')
  const [targetUrl, setTargetUrl] = useState('http://localhost:8001')
  const [apiKey, setApiKey] = useState('')
  const [demoMode, setDemoMode] = useState(true)

  const [secCategories, setSecCategories] = useState<string[]>([])
  const [qaCategories, setQaCategories] = useState<string[]>([])

  const sec = useScanState()
  const qa = useScanState()

  useEffect(() => {
    fetchCategories().then(setSecCategories).catch(() => sec.setError('Failed to load security categories'))
    fetchQaCategories().then(setQaCategories).catch(() => qa.setError('Failed to load QA categories'))
  }, [])

  useEffect(() => {
    if (demoMode) { setTargetUrl('http://localhost:8001'); setApiKey('') }
  }, [demoMode])

  const handleSecScan = makeHandleScan(sec, startScan, streamScan, targetUrl, apiKey)
  const handleQaScan = makeHandleScan(qa, startQaScan as StartFn, streamQaScan, targetUrl, apiKey)

  const active = tab === 'security' ? sec : qa
  const activeCategories = tab === 'security' ? secCategories : qaCategories
  const handleScan = tab === 'security' ? handleSecScan : handleQaScan
  const handleStop = () => { active.stopRef.current?.(); active.setStatus('idle') }

  const isQa = tab === 'qa'
  const exportRoute = isQa ? 'qa' : 'security'

  return (
    <div className="min-h-screen bg-gray-50 text-gray-900">
      <header className="bg-white border-b border-gray-200 px-6 py-4 flex items-center justify-between">
        <h1 className="text-xl font-bold text-gray-900">LLM Judge</h1>
        <span className="text-xs text-gray-500 bg-gray-100 px-2 py-1 rounded">OWASP LLM Top 10 + QA</span>
      </header>

      <div className="max-w-5xl mx-auto px-4 pt-4">
        <div className="flex gap-1 bg-gray-100 rounded-lg p-1 w-fit">
          <button
            onClick={() => setTab('security')}
            className={`px-4 py-2 rounded-md text-sm font-medium transition-colors ${
              tab === 'security'
                ? 'bg-blue-600 text-white'
                : 'text-gray-500 hover:text-gray-900'
            }`}
          >
            Security
          </button>
          <button
            onClick={() => setTab('qa')}
            className={`px-4 py-2 rounded-md text-sm font-medium transition-colors ${
              tab === 'qa'
                ? 'bg-emerald-600 text-white'
                : 'text-gray-500 hover:text-gray-900'
            }`}
          >
            QA
          </button>
        </div>
      </div>

      <main className="max-w-5xl mx-auto px-4 py-4 space-y-4">
        <TargetConfig
          targetUrl={targetUrl}
          apiKey={apiKey}
          demoMode={demoMode}
          onTargetUrlChange={setTargetUrl}
          onApiKeyChange={setApiKey}
          onDemoModeChange={setDemoMode}
        />

        <ScanControl
          categories={activeCategories}
          scanning={active.status === 'running'}
          onFullScan={() => handleScan(null)}
          onTargetedScan={(cats) => handleScan(cats)}
          onStop={handleStop}
        />

        <TestCaseManager scanType={tab} />

        {active.error && (
          <div className="bg-red-50 border border-red-200 text-red-700 rounded-lg px-4 py-3 text-sm">
            {active.error}
          </div>
        )}

        {(active.status === 'running' || active.results.length > 0) && (
          <LiveProgress
            results={active.results}
            scanning={active.status === 'running'}
            categories={activeCategories}
          />
        )}

        {active.score && (
          <>
            <Scorecard score={active.score} />
            <ExportBar
              scanId={active.scanId}
              scanDone={active.status === 'done'}
              exportRoute={exportRoute}
            />
          </>
        )}

        {active.results.length > 0 && (
          <TechniquePanel results={active.results} />
        )}
      </main>
    </div>
  )
}
