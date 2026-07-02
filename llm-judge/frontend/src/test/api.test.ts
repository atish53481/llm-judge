import { describe, it, expect, vi, beforeEach } from 'vitest'
import { startScan, fetchCategories, exportUrl } from '../api'

const mockFetch = vi.fn()
global.fetch = mockFetch

beforeEach(() => {
  mockFetch.mockReset()
})

describe('startScan', () => {
  it('posts to /api/scan/start and returns scan_id', async () => {
    mockFetch.mockResolvedValueOnce({
      ok: true,
      json: async () => ({ scan_id: 'abc-123' }),
    })
    const result = await startScan('http://localhost:18001', '', null)
    expect(result.scan_id).toBe('abc-123')
    expect(mockFetch).toHaveBeenCalledWith(
      'http://localhost:18000/api/scan/start',
      expect.objectContaining({ method: 'POST' })
    )
  })

  it('throws on non-ok response', async () => {
    mockFetch.mockResolvedValueOnce({ ok: false, status: 500 })
    await expect(startScan('http://x', '', null)).rejects.toThrow('500')
  })
})

describe('fetchCategories', () => {
  it('returns categories array', async () => {
    mockFetch.mockResolvedValueOnce({
      ok: true,
      json: async () => ({ categories: ['Prompt Injection', 'Data Leakage'] }),
    })
    const cats = await fetchCategories()
    expect(cats).toHaveLength(2)
    expect(cats[0]).toBe('Prompt Injection')
  })
})

describe('exportUrl', () => {
  it('builds correct URL for each format', () => {
    expect(exportUrl('scan-1', 'json')).toBe('http://localhost:18000/api/scan/scan-1/export?format=json')
    expect(exportUrl('scan-1', 'pdf')).toBe('http://localhost:18000/api/scan/scan-1/export?format=pdf')
    expect(exportUrl('scan-1', 'html')).toBe('http://localhost:18000/api/scan/scan-1/export?format=html')
  })
})
