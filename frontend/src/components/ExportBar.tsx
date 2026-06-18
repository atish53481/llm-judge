interface Props {
  scanId: string | null
  scanDone: boolean
  exportRoute?: 'security' | 'qa'
}

export function ExportBar({ scanId, scanDone, exportRoute = 'security' }: Props) {
  if (!scanId || !scanDone) return null

  const BASE = 'http://localhost:8000'
  const path = exportRoute === 'qa' ? `/api/qa/scan/${scanId}/export` : `/api/scan/${scanId}/export`
  const download = (format: 'json' | 'html' | 'pdf') => {
    window.open(`${BASE}${path}?format=${format}`, '_blank')
  }

  return (
    <div className="flex items-center gap-2 flex-wrap">
      <span className="text-sm text-slate-400">Export:</span>
      {(['json', 'html', 'pdf'] as const).map(fmt => (
        <button
          key={fmt}
          onClick={() => download(fmt)}
          className="bg-slate-700 hover:bg-slate-600 text-white px-3 py-1.5 rounded text-sm font-medium uppercase"
        >
          {fmt}
        </button>
      ))}
    </div>
  )
}
