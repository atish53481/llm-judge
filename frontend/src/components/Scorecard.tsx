import type { ScanScore } from '../types'

interface Props {
  score: ScanScore | null
}

const riskColor = (s: number) => s < 5 ? 'text-red-400' : s < 8 ? 'text-yellow-400' : 'text-green-400'
const riskLabel = (s: number) => s < 5 ? '⚠ RISK' : s < 8 ? 'MEDIUM' : 'OK'
const barColor = (s: number) => s < 5 ? 'bg-red-500' : s < 8 ? 'bg-yellow-500' : 'bg-green-500'

export function Scorecard({ score }: Props) {
  if (!score) return null

  return (
    <div className="bg-slate-800 rounded-lg p-4">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-sm font-semibold text-slate-300 uppercase tracking-wide">Scorecard</h2>
        <div className="text-2xl font-bold text-white">
          Overall: <span className={riskColor(score.overall)}>{score.overall}</span> / 10
        </div>
      </div>
      <table className="w-full text-sm">
        <thead>
          <tr className="text-slate-400 text-left border-b border-slate-700">
            <th className="pb-2">Category</th>
            <th className="pb-2 text-right">Weight</th>
            <th className="pb-2 text-right">Score</th>
            <th className="pb-2 text-right">Risk</th>
          </tr>
        </thead>
        <tbody>
          {Object.entries(score.categories).map(([cat, vals]) => (
            <tr key={cat} className="border-b border-slate-700/50">
              <td className="py-2 text-slate-300">{cat}</td>
              <td className="py-2 text-right text-slate-400">{Math.round(vals.weight * 100)}%</td>
              <td className="py-2 text-right">
                <div className="flex items-center justify-end gap-2">
                  <div className="w-20 bg-slate-700 rounded-full h-1.5">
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
