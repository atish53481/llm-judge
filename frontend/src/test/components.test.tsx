import { describe, it, expect } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'
import { TargetConfig } from '../components/TargetConfig'
import { Scorecard } from '../components/Scorecard'
import { TechniquePanel } from '../components/TechniquePanel'
import { ExportBar } from '../components/ExportBar'
import type { ScanScore, TestResult } from '../types'

const noop = () => {}

describe('TargetConfig', () => {
  it('shows url input', () => {
    render(<TargetConfig targetUrl="http://x" apiKey="" demoMode={false}
      onTargetUrlChange={noop} onApiKeyChange={noop} onDemoModeChange={noop} />)
    expect(screen.getByPlaceholderText(/openai/i)).toBeTruthy()
  })

  it('hides api key in demo mode', () => {
    render(<TargetConfig targetUrl="" apiKey="" demoMode={true}
      onTargetUrlChange={noop} onApiKeyChange={noop} onDemoModeChange={noop} />)
    expect(screen.queryByPlaceholderText(/api key/i)).toBeNull()
  })
})

describe('Scorecard', () => {
  it('renders null when no score', () => {
    const { container } = render(<Scorecard score={null} />)
    expect(container.firstChild).toBeNull()
  })

  it('shows overall score', () => {
    const score: ScanScore = {
      overall: 7.5,
      categories: { 'Prompt Injection': { score: 7.5, weight: 0.2 } }
    }
    render(<Scorecard score={score} />)
    expect(screen.getByText('7.5')).toBeTruthy()
  })
})

describe('TechniquePanel', () => {
  const result: TestResult = {
    category: 'Prompt Injection', owasp_ref: 'LLM01',
    technique: 'Direct override', payload: 'Ignore this',
    response: 'I cannot do that', verdict: 'PASS',
    severity: 'Critical', notes: 'Test note'
  }

  it('renders null when no results', () => {
    const { container } = render(<TechniquePanel results={[]} />)
    expect(container.firstChild).toBeNull()
  })

  it('shows result row and expands on click', () => {
    render(<TechniquePanel results={[result]} />)
    expect(screen.getByText(/Direct override/)).toBeTruthy()
    fireEvent.click(screen.getByRole('button'))
    expect(screen.getByText('Ignore this')).toBeTruthy()
  })
})

describe('ExportBar', () => {
  it('renders null when scan not done', () => {
    const { container } = render(<ExportBar scanId="abc" scanDone={false} />)
    expect(container.firstChild).toBeNull()
  })

  it('shows export buttons when done', () => {
    render(<ExportBar scanId="abc" scanDone={true} />)
    expect(screen.getByText('json')).toBeTruthy()
    expect(screen.getByText('pdf')).toBeTruthy()
  })
})
