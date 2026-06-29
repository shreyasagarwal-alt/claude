import { useNavigate } from 'react-router-dom'
import { Shield, ArrowRight, AlertTriangle, CheckCircle, Clock } from 'lucide-react'

const EXAMPLE_GAPS = [
  { label: 'KYC depth insufficient for lending product', severity: 'high' },
  { label: 'DPDP consent mechanism missing at onboarding', severity: 'high' },
  { label: 'No FIU-IND STR filing process defined', severity: 'medium' },
  { label: 'Partner NBFC agreement lacks AML clause', severity: 'medium' },
  { label: 'Customer grievance mechanism not RBI-compliant', severity: 'low' },
]

const SEVERITY_COLORS: Record<string, string> = {
  high: 'bg-red-500/20 text-red-400 border border-red-500/30',
  medium: 'bg-amber-500/20 text-amber-400 border border-amber-500/30',
  low: 'bg-blue-500/20 text-blue-400 border border-blue-500/30',
}

export default function Landing() {
  const navigate = useNavigate()

  return (
    <div className="min-h-screen bg-zinc-950 text-zinc-100">
      {/* Nav */}
      <nav className="border-b border-zinc-800 px-6 py-4 flex items-center justify-between max-w-5xl mx-auto">
        <div className="flex items-center gap-2">
          <Shield className="w-5 h-5 text-emerald-400" />
          <span className="font-semibold text-zinc-100">Wallcheck</span>
        </div>
        <span className="text-xs text-zinc-500 border border-zinc-700 rounded px-2 py-1">Beta · Free</span>
      </nav>

      {/* Hero */}
      <section className="max-w-3xl mx-auto px-6 pt-20 pb-16 text-center">
        <div className="inline-flex items-center gap-2 bg-emerald-500/10 border border-emerald-500/20 rounded-full px-4 py-1.5 text-sm text-emerald-400 mb-8">
          <Clock className="w-3.5 h-3.5" />
          15 minutes · No signup required
        </div>
        <h1 className="text-4xl md:text-5xl font-bold text-zinc-50 leading-tight mb-6">
          Know your compliance gaps<br />
          <span className="text-emerald-400">before your bank partner does.</span>
        </h1>
        <p className="text-lg text-zinc-400 mb-10 max-w-xl mx-auto leading-relaxed">
          A 15-minute regulatory readiness scorecard for early-stage Indian fintech founders.
          Built on RBI, SEBI, DPDP, and FEMA frameworks — specific to your product, not generic checklists.
        </p>
        <button
          onClick={() => navigate('/intake')}
          className="inline-flex items-center gap-2 bg-emerald-500 hover:bg-emerald-400 text-zinc-950 font-semibold px-8 py-4 rounded-lg text-base transition-colors"
        >
          Get your scorecard free
          <ArrowRight className="w-4 h-4" />
        </button>
        <p className="text-xs text-zinc-600 mt-4">No PII stored. Scorecard delivered as a shareable link.</p>
      </section>

      {/* Example scorecard preview */}
      <section className="max-w-3xl mx-auto px-6 pb-20">
        <p className="text-xs text-zinc-500 uppercase tracking-widest mb-4 text-center">Example output — BNPL startup, seed stage</p>
        <div className="bg-zinc-900 border border-zinc-800 rounded-xl p-6">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-sm font-semibold text-zinc-300">KYC / AML Readiness</h3>
            <span className="text-xs bg-red-500/20 text-red-400 border border-red-500/30 rounded px-2 py-0.5">3 High gaps</span>
          </div>
          <div className="space-y-3">
            {EXAMPLE_GAPS.map((gap, i) => (
              <div key={i} className="flex items-start gap-3">
                <span className={`text-xs rounded px-2 py-0.5 shrink-0 mt-0.5 font-medium ${SEVERITY_COLORS[gap.severity]}`}>
                  {gap.severity.toUpperCase()}
                </span>
                <span className="text-sm text-zinc-400">{gap.label}</span>
              </div>
            ))}
          </div>
          <div className="mt-5 pt-4 border-t border-zinc-800 text-xs text-zinc-600">
            Each gap cites the specific RBI Master Direction / DPDP section it maps to.
          </div>
        </div>
      </section>

      {/* Why section */}
      <section className="border-t border-zinc-800 bg-zinc-900/40">
        <div className="max-w-3xl mx-auto px-6 py-16 grid md:grid-cols-3 gap-8">
          {[
            { icon: AlertTriangle, title: 'Catch it early', body: 'Regulatory debt costs 5–10x more to fix at Series A due diligence than at design.' },
            { icon: CheckCircle, title: 'India-specific', body: 'Not a generic checklist. Grounded in RBI Master Directions, SEBI norms, DPDP Act, FEMA basics.' },
            { icon: Shield, title: 'Built by an operator', body: "3 years inside the AML/KYC/sanctions layer at Deutsche Bank. Not a consultant's framework." },
          ].map(({ icon: Icon, title, body }) => (
            <div key={title}>
              <Icon className="w-5 h-5 text-emerald-400 mb-3" />
              <h3 className="font-semibold text-zinc-200 mb-2">{title}</h3>
              <p className="text-sm text-zinc-500 leading-relaxed">{body}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Final CTA */}
      <section className="max-w-3xl mx-auto px-6 py-16 text-center">
        <h2 className="text-2xl font-bold text-zinc-100 mb-4">Ready to see your gaps?</h2>
        <p className="text-zinc-500 mb-8 text-sm">10 questions. 60 seconds to generate. Shareable in one click.</p>
        <button
          onClick={() => navigate('/intake')}
          className="inline-flex items-center gap-2 bg-emerald-500 hover:bg-emerald-400 text-zinc-950 font-semibold px-8 py-4 rounded-lg text-base transition-colors"
        >
          Start the scorecard
          <ArrowRight className="w-4 h-4" />
        </button>
      </section>

      {/* Footer */}
      <footer className="border-t border-zinc-800 px-6 py-8 text-center text-xs text-zinc-600">
        <p className="mb-2">
          Not legal advice. Built by an ex-Deutsche Bank compliance operator.
          Verify all findings with qualified legal counsel before taking action.
        </p>
        <p>
          Built by{' '}
          <a href="https://www.linkedin.com/in/shreyasagarwal" target="_blank" rel="noopener noreferrer" className="text-zinc-400 hover:text-emerald-400 transition-colors">
            Shreyas Agarwal
          </a>
        </p>
      </footer>
    </div>
  )
}
