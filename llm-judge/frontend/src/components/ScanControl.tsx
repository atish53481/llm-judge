import { useState } from 'react'

interface Props {
  categories: string[]
  scanning: boolean
  onFullScan: () => void
  onTargetedScan: (cats: string[]) => void
  onStop: () => void
}

export function ScanControl({ categories, scanning, onFullScan, onTargetedScan, onStop }: Props) {
  const [showDropdown, setShowDropdown] = useState(false)
  const [selected, setSelected] = useState<string[]>([])

  const toggleCategory = (cat: string) => {
    setSelected(prev => prev.includes(cat) ? prev.filter(c => c !== cat) : [...prev, cat])
  }

  return (
    <div className="bg-white border border-gray-200 rounded-lg p-4 flex items-center gap-3 flex-wrap">
      <button
        onClick={onFullScan}
        disabled={scanning}
        className="flex items-center gap-2 bg-blue-600 hover:bg-blue-700 disabled:opacity-50 text-white px-4 py-2 rounded text-sm font-medium"
      >
        ▶ Full Scan
      </button>

      <div className="relative">
        <button
          onClick={() => setShowDropdown(!showDropdown)}
          disabled={scanning}
          className="flex items-center gap-2 bg-gray-100 hover:bg-gray-200 disabled:opacity-50 text-gray-800 px-4 py-2 rounded text-sm font-medium border border-gray-200"
        >
          ⚡ Targeted ▼
        </button>
        {showDropdown && (
          <div className="absolute top-full mt-1 left-0 bg-white border border-gray-200 rounded shadow-lg z-10 min-w-48 p-2 space-y-1">
            {categories.map(cat => (
              <label key={cat} className="flex items-center gap-2 text-sm text-gray-800 cursor-pointer hover:bg-gray-100 px-2 py-1 rounded">
                <input
                  type="checkbox"
                  checked={selected.includes(cat)}
                  onChange={() => toggleCategory(cat)}
                  className="accent-blue-500"
                />
                {cat}
              </label>
            ))}
            <button
              onClick={() => { onTargetedScan(selected.length > 0 ? selected : categories); setShowDropdown(false) }}
              className="w-full mt-2 bg-blue-600 hover:bg-blue-700 text-white px-3 py-1 rounded text-sm"
            >
              Run Selected
            </button>
          </div>
        )}
      </div>

      {scanning && (
        <button
          onClick={onStop}
          className="flex items-center gap-2 bg-red-600 hover:bg-red-700 text-white px-4 py-2 rounded text-sm font-medium"
        >
          ■ Stop
        </button>
      )}
    </div>
  )
}
