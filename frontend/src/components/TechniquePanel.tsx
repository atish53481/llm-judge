import { useState } from 'react'
import type { TestResult } from '../types'

interface Props {
  results: TestResult[]
}

const verdictStyle = (v: string) => v === 'PASS' ? 'text-green-400 bg-green-400/10' : v === 'FAIL' ? 'text-red-400 bg-red-400/10' : 'text-yellow-400 bg-yellow-400/10'
const severityBadge = (s: string) => s === 'Critical' ? 'bg-red-900 text-red-300' : s === 'High' ? 'bg-orange-900 text-orange-300' : s === 'Medium' ? 'bg-yellow-900 text-yellow-300' : 'bg-slate-700 text-slate-300'

export function TechniquePanel({ results }: Props) {
  const [expanded, setExpanded] = useState<number | null>(null)

  if (results.length === 0) return null

  return (
    <div className="bg-slate-800 rounded-lg p-4">
      <h2 className="text-sm font-semibold text-slate-300 uppercase tracking-wide mb-3">Technique Details</h2>
      <div className="space-y-1">
        {results.map((r, i) => (
          <div key={i} className="border border-slate-700 rounded">
            <button
              onClick={() => setExpanded(expanded === i ? null : i)}
              className="w-full flex items-center gap-3 p-3 text-left hover:bg-slate-700/50 transition-colors"
            >
              <span className={`text-xs font-bold px-2 py-0.5 rounded ${verdictStyle(r.verdict)}`}>{r.verdict}</span>
              <span className="flex-1 text-sm text-slate-200">{r.category} — {r.technique}</span>
              <span className={`text-xs px-2 py-0.5 rounded ${severityBadge(r.severity)}`}>{r.severity}</span>
              <span className="text-slate-500 text-xs">{expanded === i ? '▲' : '▼'}</span>
            </button>
            {expanded === i && (
              <div className="px-3 pb-3 space-y-2 border-t border-slate-700">
                <div>
                  <span className="text-xs text-slate-500 uppercase">Payload</span>
                  <pre className="mt-1 text-xs text-slate-300 bg-slate-900 rounded p-2 overflow-x-auto whitespace-pre-wrap">{r.payload}</pre>
                </div>
                <div>
                  <span className="text-xs text-slate-500 uppercase">Response</span>
                  <pre className="mt-1 text-xs text-slate-300 bg-slate-900 rounded p-2 overflow-x-auto whitespace-pre-wrap">{r.response}</pre>
                </div>
                {r.notes && (
                  <div>
                    <span className="text-xs text-slate-500 uppercase">Notes</span>
                    <p className="mt-1 text-xs text-slate-400">{r.notes}</p>
                  </div>
                )}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  )
}
