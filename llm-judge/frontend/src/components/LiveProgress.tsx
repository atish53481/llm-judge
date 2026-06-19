import type { TestResult } from '../types'

interface Props {
  results: TestResult[]
  scanning: boolean
  categories: string[]
}

const verdictColor = (v: string) => v === 'PASS' ? 'text-green-600' : v === 'FAIL' ? 'text-red-600' : 'text-yellow-600'
const verdictIcon = (v: string) => v === 'PASS' ? '✓' : v === 'FAIL' ? '✗' : '~'

export function LiveProgress({ results, scanning, categories }: Props) {
  const byCategory = categories.reduce<Record<string, TestResult[]>>((acc, cat) => {
    acc[cat] = results.filter(r => r.category === cat)
    return acc
  }, {})

  return (
    <div className="bg-white border border-gray-200 rounded-lg p-4 space-y-2">
      <h2 className="text-sm font-semibold text-gray-700 uppercase tracking-wide mb-3">Live Progress</h2>
      {categories.map(cat => {
        const catResults = byCategory[cat] ?? []
        const hasResults = catResults.length > 0
        const fails = catResults.filter(r => r.verdict === 'FAIL').length
        const passes = catResults.filter(r => r.verdict === 'PASS').length
        const score = hasResults ? ((passes * 10 + catResults.filter(r => r.verdict === 'PARTIAL').length * 5) / (catResults.length * 10) * 10).toFixed(1) : null

        return (
          <div key={cat} className="flex items-center gap-3 text-sm">
            <span className={`w-4 ${hasResults ? verdictColor(fails > 0 ? 'FAIL' : 'PASS') : 'text-gray-400'}`}>
              {hasResults ? verdictIcon(fails > 0 ? 'FAIL' : 'PASS') : '○'}
            </span>
            <span className="w-40 text-gray-600 truncate">{cat}</span>
            <div className="flex-1 bg-gray-200 rounded-full h-2">
              <div
                className={`h-2 rounded-full transition-all ${fails > 0 ? 'bg-red-500' : 'bg-green-500'}`}
                style={{ width: hasResults ? '100%' : scanning ? '30%' : '0%' }}
              />
            </div>
            <span className="w-24 text-right text-gray-500">
              {hasResults ? `${score}/10` : (scanning ? 'PENDING' : '—')}
            </span>
          </div>
        )
      })}
    </div>
  )
}
