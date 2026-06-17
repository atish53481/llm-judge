import { useState, useEffect, useRef } from 'react'
import type { TestResult, ScanScore, ScanStatus } from './types'
import { startScan, fetchCategories, streamScan } from './api'
import {
  TargetConfig,
  ScanControl,
  LiveProgress,
  Scorecard,
  TechniquePanel,
  ExportBar,
} from './components'

export default function App() {
  const [targetUrl, setTargetUrl] = useState('http://localhost:8001')
  const [apiKey, setApiKey] = useState('')
  const [demoMode, setDemoMode] = useState(true)
  const [categories, setCategories] = useState<string[]>([])
  const [results, setResults] = useState<TestResult[]>([])
  const [score, setScore] = useState<ScanScore | null>(null)
  const [status, setStatus] = useState<ScanStatus>('idle')
  const [scanId, setScanId] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)
  const stopRef = useRef<(() => void) | null>(null)

  useEffect(() => {
    fetchCategories()
      .then(setCategories)
      .catch(() => setError('Failed to load categories — is the backend running?'))
  }, [])

  useEffect(() => {
    if (demoMode) {
      setTargetUrl('http://localhost:8001')
      setApiKey('')
    }
  }, [demoMode])

  const handleScan = async (selectedCategories: string[] | null) => {
    if (status === 'running') return
    setResults([])
    setScore(null)
    setError(null)
    setStatus('running')

    try {
      const { scan_id } = await startScan(targetUrl, apiKey, selectedCategories)
      setScanId(scan_id)

      const stop = streamScan(
        scan_id,
        (result) => setResults(prev => [...prev, result]),
        (finalScore) => {
          setScore(finalScore)
          setStatus('done')
        },
        (err) => {
          setError(err.message)
          setStatus('error')
        }
      )
      stopRef.current = stop
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Scan failed')
      setStatus('error')
    }
  }

  const handleStop = () => {
    stopRef.current?.()
    setStatus('idle')
  }

  return (
    <div className="min-h-screen bg-slate-900 text-white">
      <header className="bg-slate-800 border-b border-slate-700 px-6 py-4 flex items-center justify-between">
        <h1 className="text-xl font-bold text-white">
          LLM Security Judge
        </h1>
        <span className="text-xs text-slate-400 bg-slate-700 px-2 py-1 rounded">OWASP LLM Top 10</span>
      </header>

      <main className="max-w-5xl mx-auto px-4 py-6 space-y-4">
        <TargetConfig
          targetUrl={targetUrl}
          apiKey={apiKey}
          demoMode={demoMode}
          onTargetUrlChange={setTargetUrl}
          onApiKeyChange={setApiKey}
          onDemoModeChange={setDemoMode}
        />

        <ScanControl
          categories={categories}
          scanning={status === 'running'}
          onFullScan={() => handleScan(null)}
          onTargetedScan={(cats) => handleScan(cats)}
          onStop={handleStop}
        />

        {error && (
          <div className="bg-red-900/50 border border-red-700 text-red-300 rounded-lg px-4 py-3 text-sm">
            {error}
          </div>
        )}

        {(status === 'running' || results.length > 0) && (
          <LiveProgress
            results={results}
            scanning={status === 'running'}
            categories={categories}
          />
        )}

        {score && (
          <>
            <Scorecard score={score} />
            <ExportBar scanId={scanId} scanDone={status === 'done'} />
          </>
        )}

        {results.length > 0 && (
          <TechniquePanel results={results} />
        )}
      </main>
    </div>
  )
}
