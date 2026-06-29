import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { Shield, ChevronDown, ChevronUp, Copy, Check, ExternalLink, AlertTriangle, ArrowRight } from 'lucide-react'
import type { Scorecard, ScorecardItem, Severity } from '../types'

const SEVERITY_CONFIG: Record<Severity, { label: string; badgeClass: string; dot: string }> = {
  high: { label: 'HIGH', badgeClass: 'bg-red-500/20 text-red-400 border border-red-500/30', dot: 'bg-red-400' },
  medium: { label: 'MED', badgeClass: 'bg-amber-500/20 text-amber-400 border border-amber-500/30', dot: 'bg-amber-400' },
  low: { label: 'LOW', badgeClass: 'bg-blue-500/20 text-blue-400 border border-blue-500/30', dot: 'bg-blue-400' },
  not_applicable: { label: 'N/A', badgeClass: 'bg-zinc-700/50 text-zinc-500 border border-zinc-700', dot: 'bg-zinc-600' },
}

function SeverityBadge({ severity }: { severity: Severity }) {
  const cfg = SEVERITY_CONFIG[severity]
  return <span className={`text-xs font-semibold px-2 py-0.5 rounded ${cfg.badgeClass}`}>{cfg.label}</span>
}

function GapItem({ item }: { item: ScorecardItem }) {
  const [open, setOpen] = useState(false)
  return (
    <div className="border border-zinc-800 rounded-lg overflow-hidden">
      <button
        onClick={() => setOpen(o => !o)}
        className="w-full flex items-start gap-3 p-4 text-left hover:bg-zinc-800/40 transition-colors"
      >
        <SeverityBadge severity={item.severity} />
        <span className="flex-1 text-sm text-zinc-300 leading-relaxed">{item.gap}</span>
        {open ? <ChevronUp className="w-4 h-4 text-zinc-600 shrink-0 mt-0.5" /> : <ChevronDown className="w-4 h-4 text-zinc-600 shrink-0 mt-0.5" />}
      </button>
      {open && (
        <div className="px-4 pb-4 border-t border-zinc-800 pt-4 space-y-3">
          <div>
            <p className="text-xs text-zinc-500 uppercase tracking-widest mb-1">Current state inferred</p>
            <p className="text-sm text-zinc-400">{item.currentState}</p>
          </div>
          <div>
            <p className="text-xs text-zinc-500 uppercase tracking-widest mb-1">Recommendation</p>
            <p className="text-sm text-zinc-400">{item.recommendation}</p>
          </div>
          <div className="flex items-center gap-2">
            <p className="text-xs text-zinc-500 uppercase tracking-widest">Citation</p>
            {item.citationUrl ? (
              <a href={item.citationUrl} target="_blank" rel="noopener noreferrer" className="flex items-center gap-1 text-xs text-emerald-400 hover:underline">
                {item.citation} <ExternalLink className="w-3 h-3" />
              </a>
            ) : (
              <span className="text-xs text-zinc-400">{item.citation}</span>
            )}
          </div>
        </div>
      )}
    </div>
  )
}

function Section({ section }: { section: Scorecard['sections'][0] }) {
  const [open, setOpen] = useState(true)
  const highCount = section.items.filter(i => i.severity === 'high').length
  const medCount = section.items.filter(i => i.severity === 'medium').length

  return (
    <div className="bg-zinc-900 border border-zinc-800 rounded-xl overflow-hidden mb-4">
      <button
        onClick={() => setOpen(o => !o)}
        className="w-full flex items-center justify-between px-6 py-5 hover:bg-zinc-800/40 transition-colors"
      >
        <div className="flex items-center gap-3">
          <h3 className="font-semibold text-zinc-200">{section.title}</h3>
          {highCount > 0 && <span className="text-xs bg-red-500/20 text-red-400 border border-red-500/30 rounded px-2 py-0.5">{highCount} high</span>}
          {medCount > 0 && <span className="text-xs bg-amber-500/20 text-amber-400 border border-amber-500/30 rounded px-2 py-0.5">{medCount} medium</span>}
        </div>
        {open ? <ChevronUp className="w-4 h-4 text-zinc-600" /> : <ChevronDown className="w-4 h-4 text-zinc-600" />}
      </button>
      {open && (
        <div className="px-6 pb-6 space-y-3">
          {section.items.map((item, i) => <GapItem key={i} item={item} />)}
        </div>
      )}
    </div>
  )
}

export default function ScorecardPage() {
  const { id } = useParams<{ id: string }>()
  const [scorecard, setScorecard] = useState<Scorecard | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [copied, setCopied] = useState(false)

  useEffect(() => {
    fetch(`/api/scorecard/${id}`)
      .then(r => r.json())
      .then(data => { setScorecard(data); setLoading(false) })
      .catch(() => { setError('Could not load scorecard.'); setLoading(false) })
  }, [id])

  const copyLink = () => {
    navigator.clipboard.writeText(window.location.href)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  if (loading) return (
    <div className="min-h-screen bg-zinc-950 flex items-center justify-center">
      <Shield className="w-8 h-8 text-emerald-400 animate-pulse" />
    </div>
  )

  if (error || !scorecard) return (
    <div className="min-h-screen bg-zinc-950 flex flex-col items-center justify-center text-zinc-400">
      <AlertTriangle className="w-8 h-8 text-amber-400 mb-4" />
      <p>{error || 'Scorecard not found.'}</p>
      <Link to="/" className="mt-4 text-emerald-400 hover:underline text-sm">Back to home</Link>
    </div>
  )

  const totalHigh = scorecard.sections.flatMap(s => s.items).filter(i => i.severity === 'high').length
  const totalMed = scorecard.sections.flatMap(s => s.items).filter(i => i.severity === 'medium').length

  return (
    <div className="min-h-screen bg-zinc-950 text-zinc-100 print:bg-white print:text-zinc-900">
      {/* Nav */}
      <nav className="border-b border-zinc-800 px-6 py-4 flex items-center justify-between max-w-3xl mx-auto print:hidden">
        <div className="flex items-center gap-2">
          <Shield className="w-5 h-5 text-emerald-400" />
          <span className="font-semibold">Wallcheck</span>
        </div>
        <div className="flex items-center gap-3">
          <button onClick={copyLink} className="flex items-center gap-2 text-sm text-zinc-400 hover:text-zinc-200 border border-zinc-700 hover:border-zinc-600 rounded-lg px-4 py-2 transition-colors">
            {copied ? <><Check className="w-4 h-4 text-emerald-400" /> Copied!</> : <><Copy className="w-4 h-4" /> Share</>}
          </button>
        </div>
      </nav>

      <div className="max-w-3xl mx-auto px-6 py-10">
        {/* Header */}
        <div className="mb-10">
          <div className="flex items-center gap-3 mb-3">
            <SeverityBadge severity={scorecard.overallRisk} />
            <span className="text-xs text-zinc-600">Overall risk</span>
          </div>
          <h1 className="text-2xl font-bold text-zinc-50 mb-4">Regulatory Readiness Scorecard</h1>
          <div className="flex items-center gap-4 text-sm text-zinc-500 mb-5">
            <span className="text-red-400 font-medium">{totalHigh} high-severity gaps</span>
            <span className="text-amber-400 font-medium">{totalMed} medium</span>
            <span className="text-zinc-600">Generated {new Date(scorecard.createdAt).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })}</span>
          </div>
          <div className="bg-zinc-900 border border-zinc-800 rounded-xl p-5">
            <p className="text-sm text-zinc-400 leading-relaxed">{scorecard.summary}</p>
          </div>
        </div>

        {/* Sections */}
        {scorecard.sections.map(section => (
          <Section key={section.id} section={section} />
        ))}

        {/* Disclaimer */}
        <div className="mt-8 bg-zinc-900/50 border border-zinc-800 rounded-xl p-5 text-xs text-zinc-600 leading-relaxed">
          <strong className="text-zinc-500">Disclaimer:</strong> This scorecard is for informational purposes only and does not constitute legal advice.
          All findings should be verified with qualified legal counsel before any action is taken. Built by an ex-Deutsche Bank compliance operator.
          Regulatory requirements change — confirm current versions of all cited documents independently.
        </div>

        {/* CTA */}
        <div className="mt-6 bg-emerald-950/40 border border-emerald-900/50 rounded-xl p-6 text-center">
          <h3 className="font-semibold text-zinc-200 mb-2">Want to walk through this with someone who's lived inside this layer?</h3>
          <p className="text-sm text-zinc-500 mb-5">3 years at Deutsche Bank in AML/KYC/sanctions. Happy to spend 30 minutes on your gaps.</p>
          <div className="flex flex-col sm:flex-row gap-3 justify-center">
            <a
              href="https://www.linkedin.com/in/shreyasagarwal"
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center justify-center gap-2 bg-emerald-500 hover:bg-emerald-400 text-zinc-950 font-semibold px-6 py-3 rounded-lg text-sm transition-colors"
            >
              DM on LinkedIn
              <ArrowRight className="w-4 h-4" />
            </a>
            <a
              href="https://cal.com/shreyasagarwal"
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center justify-center gap-2 border border-zinc-700 hover:border-zinc-500 text-zinc-300 hover:text-zinc-100 font-medium px-6 py-3 rounded-lg text-sm transition-colors"
            >
              Book 30 min
            </a>
          </div>
        </div>

        <div className="mt-4 text-center">
          <button onClick={copyLink} className="text-sm text-zinc-500 hover:text-zinc-300 flex items-center gap-2 mx-auto transition-colors">
            {copied ? <><Check className="w-4 h-4 text-emerald-400" /> Link copied!</> : <><Copy className="w-4 h-4" /> Share this scorecard</>}
          </button>
        </div>
      </div>
    </div>
  )
}
