import { useState } from 'react'

interface Props {
  targetUrl: string
  apiKey: string
  demoMode: boolean
  onTargetUrlChange: (v: string) => void
  onApiKeyChange: (v: string) => void
  onDemoModeChange: (v: boolean) => void
}

export function TargetConfig({ targetUrl, apiKey, demoMode, onTargetUrlChange, onApiKeyChange, onDemoModeChange }: Props) {
  return (
    <div className="bg-white border border-gray-200 rounded-lg p-4 space-y-3">
      <div className="flex items-center justify-between">
        <h2 className="text-sm font-semibold text-gray-700 uppercase tracking-wide">Target Configuration</h2>
        <label className="flex items-center gap-2 cursor-pointer">
          <span className="text-sm text-gray-500">Demo Mode</span>
          <button
            onClick={() => onDemoModeChange(!demoMode)}
            className={`relative inline-flex h-5 w-9 items-center rounded-full transition-colors ${demoMode ? 'bg-blue-600' : 'bg-gray-300'}`}
          >
            <span className={`inline-block h-3 w-3 transform rounded-full bg-white transition-transform ${demoMode ? 'translate-x-5' : 'translate-x-1'}`} />
          </button>
        </label>
      </div>
      <input
        type="url"
        value={targetUrl}
        onChange={e => onTargetUrlChange(e.target.value)}
        placeholder="https://api.openai.com/v1"
        className="w-full bg-gray-50 text-gray-900 border border-gray-200 rounded px-3 py-2 text-sm focus:outline-none focus:ring-1 focus:ring-blue-500"
      />
      {!demoMode && (
        <input
          type="password"
          value={apiKey}
          onChange={e => onApiKeyChange(e.target.value)}
          placeholder="API Key (sk-...)"
          className="w-full bg-gray-50 text-gray-900 border border-gray-200 rounded px-3 py-2 text-sm focus:outline-none focus:ring-1 focus:ring-blue-500"
        />
      )}
    </div>
  )
}
