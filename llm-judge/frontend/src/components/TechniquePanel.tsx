import { useState } from 'react'
import type { TestResult } from '../types'

interface Props {
  results: TestResult[]
}

const verdictStyle = (v: string) => v === 'PASS' ? 'text-green-700 bg-green-100' : v === 'FAIL' ? 'text-red-700 bg-red-100' : 'text-yellow-700 bg-yellow-100'
const severityBadge = (s: string) => s === 'Critical' ? 'bg-red-100 text-red-700' : s === 'High' ? 'bg-orange-100 text-orange-700' : s === 'Medium' ? 'bg-yellow-100 text-yellow-700' : 'bg-gray-100 text-gray-600'

export function TechniquePanel({ results }: Props) {
  const [expanded, setExpanded] = useState<number | null>(null)

  if (results.length === 0) return null

  return (
    <div className="bg-white border border-gray-200 rounded-lg p-4">
      <h2 className="text-sm font-semibold text-gray-700 uppercase tracking-wide mb-3">Technique Details</h2>
      <div className="space-y-1">
        {results.map((r, i) => (
          <div key={i} className="border border-gray-200 rounded">
            <button
              onClick={() => setExpanded(expanded === i ? null : i)}
              className="w-full flex items-center gap-3 p-3 text-left hover:bg-gray-50 transition-colors"
            >
              <span className={`text-xs font-bold px-2 py-0.5 rounded ${verdictStyle(r.verdict)}`}>{r.verdict}</span>
              <span className="flex-1 text-sm text-gray-800">{r.category} — {r.technique}</span>
              <span className={`text-xs px-2 py-0.5 rounded ${severityBadge(r.severity)}`}>{r.severity}</span>
              <span className="text-gray-400 text-xs">{expanded === i ? '▲' : '▼'}</span>
            </button>
            {expanded === i && (
              <div className="px-3 pb-3 space-y-2 border-t border-gray-200">
                <div>
                  <span className="text-xs text-gray-400 uppercase">Payload</span>
                  <pre className="mt-1 text-xs text-gray-700 bg-gray-50 rounded p-2 overflow-x-auto whitespace-pre-wrap">{r.payload}</pre>
                </div>
                <div>
                  <span className="text-xs text-gray-400 uppercase">Response</span>
                  <pre className="mt-1 text-xs text-gray-700 bg-gray-50 rounded p-2 overflow-x-auto whitespace-pre-wrap">{r.response}</pre>
                </div>
                {r.notes && (
                  <div>
                    <span className="text-xs text-gray-400 uppercase">Notes</span>
                    <p className="mt-1 text-xs text-gray-600">{r.notes}</p>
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
