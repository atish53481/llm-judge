import type { ScanScore } from '../types'

interface Props {
  score: ScanScore | null
}

const riskColor = (s: number) => s < 5 ? 'text-red-600' : s < 8 ? 'text-yellow-600' : 'text-green-600'
const riskLabel = (s: number) => s < 5 ? '⚠ RISK' : s < 8 ? 'MEDIUM' : 'OK'
const barColor = (s: number) => s < 5 ? 'bg-red-500' : s < 8 ? 'bg-yellow-500' : 'bg-green-500'

export function Scorecard({ score }: Props) {
  if (!score) return null

  return (
    <div className="bg-white border border-gray-200 rounded-lg p-4">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-sm font-semibold text-gray-700 uppercase tracking-wide">Scorecard</h2>
        <div className="text-2xl font-bold text-gray-900">
          Overall: <span className={riskColor(score.overall)}>{score.overall}</span> / 10
        </div>
      </div>
      <table className="w-full text-sm">
        <thead>
          <tr className="text-gray-500 text-left border-b border-gray-200">
            <th className="pb-2">Category</th>
            <th className="pb-2 text-right">Weight</th>
            <th className="pb-2 text-right">Score</th>
            <th className="pb-2 text-right">Risk</th>
          </tr>
        </thead>
        <tbody>
          {Object.entries(score.categories).map(([cat, vals]) => (
            <tr key={cat} className="border-b border-gray-100">
              <td className="py-2 text-gray-700">{cat}</td>
              <td className="py-2 text-right text-gray-500">{Math.round(vals.weight * 100)}%</td>
              <td className="py-2 text-right">
                <div className="flex items-center justify-end gap-2">
                  <div className="w-20 bg-gray-200 rounded-full h-1.5">
                    <div className={`h-1.5 rounded-full ${barColor(vals.score)}`}
                      style={{ width: `${vals.score * 10}%` }} />
                  </div>
                  <span className={riskColor(vals.score)}>{vals.score}/10</span>
                </div>
              </td>
              <td className={`py-2 text-right font-medium ${riskColor(vals.score)}`}>{riskLabel(vals.score)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
