import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Shield, ArrowRight, ArrowLeft } from 'lucide-react'
import type { IntakeData } from '../types'

const STEPS = [
  { id: 'product', label: 'Your Product', questions: ['productCategory', 'userJourney', 'mauRange'] },
  { id: 'money', label: 'Money Flows', questions: ['holdsFunds', 'partnerBank', 'settlementModel'] },
  { id: 'kyc', label: 'KYC / Identity', questions: ['kycDepth', 'kycOwner'] },
  { id: 'data', label: 'Data Handling', questions: ['piiCollected', 'dataStorage', 'dataSharing'] },
  { id: 'geography', label: 'Geography', questions: ['geography', 'giftCity'] },
  { id: 'posture', label: 'Compliance Posture', questions: ['hasLegalCounsel', 'priorRegulatoryContact'] },
]

const EMPTY: IntakeData = {
  productCategory: '',
  userJourney: '',
  mauRange: '',
  holdsFunds: '',
  partnerBank: '',
  settlementModel: '',
  kycDepth: '',
  kycOwner: '',
  piiCollected: [],
  dataStorage: '',
  dataSharing: '',
  geography: '',
  giftCity: '',
  hasLegalCounsel: '',
  priorRegulatoryContact: '',
}

type RadioGroupProps = { label: string; name: keyof IntakeData; options: { value: string; label: string }[]; value: string; onChange: (v: string) => void }
function RadioGroup({ label, name, options, value, onChange }: RadioGroupProps) {
  return (
    <div className="mb-6">
      <label className="block text-sm font-medium text-zinc-300 mb-3">{label}</label>
      <div className="grid grid-cols-1 gap-2">
        {options.map(opt => (
          <label key={opt.value} className={`flex items-center gap-3 p-3 rounded-lg border cursor-pointer transition-colors ${value === opt.value ? 'border-emerald-500 bg-emerald-500/10' : 'border-zinc-700 bg-zinc-900 hover:border-zinc-600'}`}>
            <input type="radio" name={String(name)} value={opt.value} checked={value === opt.value} onChange={() => onChange(opt.value)} className="accent-emerald-500" />
            <span className="text-sm text-zinc-300">{opt.label}</span>
          </label>
        ))}
      </div>
    </div>
  )
}

type CheckGroupProps = { label: string; options: { value: string; label: string }[]; value: string[]; onChange: (v: string[]) => void }
function CheckGroup({ label, options, value, onChange }: CheckGroupProps) {
  const toggle = (v: string) => value.includes(v) ? onChange(value.filter(x => x !== v)) : onChange([...value, v])
  return (
    <div className="mb-6">
      <label className="block text-sm font-medium text-zinc-300 mb-3">{label} <span className="text-zinc-500">(select all that apply)</span></label>
      <div className="grid grid-cols-1 gap-2">
        {options.map(opt => (
          <label key={opt.value} className={`flex items-center gap-3 p-3 rounded-lg border cursor-pointer transition-colors ${value.includes(opt.value) ? 'border-emerald-500 bg-emerald-500/10' : 'border-zinc-700 bg-zinc-900 hover:border-zinc-600'}`}>
            <input type="checkbox" value={opt.value} checked={value.includes(opt.value)} onChange={() => toggle(opt.value)} className="accent-emerald-500" />
            <span className="text-sm text-zinc-300">{opt.label}</span>
          </label>
        ))}
      </div>
    </div>
  )
}

type TextareaFieldProps = { label: string; placeholder: string; value: string; onChange: (v: string) => void }
function TextareaField({ label, placeholder, value, onChange }: TextareaFieldProps) {
  return (
    <div className="mb-6">
      <label className="block text-sm font-medium text-zinc-300 mb-2">{label}</label>
      <textarea
        rows={3}
        value={value}
        onChange={e => onChange(e.target.value)}
        placeholder={placeholder}
        className="w-full bg-zinc-900 border border-zinc-700 rounded-lg px-4 py-3 text-sm text-zinc-200 placeholder-zinc-600 focus:outline-none focus:border-emerald-500 transition-colors resize-none"
      />
    </div>
  )
}

export default function Intake() {
  const [step, setStep] = useState(0)
  const [data, setData] = useState<IntakeData>({ ...EMPTY })
  const [loading, setLoading] = useState(false)
  const navigate = useNavigate()

  const set = (field: keyof IntakeData, value: string | string[]) =>
    setData(d => ({ ...d, [field]: value }))

  const stepValid = () => {
    const current = STEPS[step]
    return current.questions.every(q => {
      const v = data[q as keyof IntakeData]
      return Array.isArray(v) ? v.length > 0 : v.trim() !== ''
    })
  }

  const handleSubmit = async () => {
    setLoading(true)
    try {
      const res = await fetch('/api/generate-scorecard', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data),
      })
      const { id } = await res.json()
      navigate(`/scorecard/${id}`)
    } catch {
      navigate('/generating', { state: { intake: data } })
    }
  }

  const progress = ((step + 1) / STEPS.length) * 100

  return (
    <div className="min-h-screen bg-zinc-950 text-zinc-100">
      <nav className="border-b border-zinc-800 px-6 py-4 flex items-center gap-2 max-w-2xl mx-auto">
        <Shield className="w-5 h-5 text-emerald-400" />
        <span className="font-semibold">Wallcheck</span>
      </nav>

      <div className="max-w-2xl mx-auto px-6 py-10">
        {/* Progress */}
        <div className="mb-8">
          <div className="flex justify-between text-xs text-zinc-500 mb-2">
            <span>{STEPS[step].label}</span>
            <span>Step {step + 1} of {STEPS.length}</span>
          </div>
          <div className="h-1.5 bg-zinc-800 rounded-full">
            <div className="h-1.5 bg-emerald-500 rounded-full transition-all duration-300" style={{ width: `${progress}%` }} />
          </div>
        </div>

        {/* Step content */}
        <div className="bg-zinc-900 border border-zinc-800 rounded-xl p-8">
          {step === 0 && (
            <>
              <RadioGroup
                label="Q1. What best describes your product?"
                name="productCategory"
                value={data.productCategory}
                onChange={v => set('productCategory', v)}
                options={[
                  { value: 'bnpl', label: 'BNPL / Consumer lending' },
                  { value: 'sme_lending', label: 'SME / Embedded lending' },
                  { value: 'pa_pg', label: 'Payment Aggregator / Gateway' },
                  { value: 'prepaid_wallet', label: 'Prepaid wallet / Neo-banking' },
                  { value: 'wealth_robo', label: 'Wealth / Robo-advisor / Micro-investing' },
                  { value: 'cross_border', label: 'Cross-border / Remittance / GIFT City' },
                  { value: 'other', label: 'Other fintech product' },
                ]}
              />
              <TextareaField
                label="Q2. Describe your core user journey in 2–3 sentences."
                placeholder="e.g. A customer signs up via Aadhaar eKYC, gets a credit line, and repays via UPI. We disburse via partner NBFC."
                value={data.userJourney}
                onChange={v => set('userJourney', v)}
              />
              <RadioGroup
                label="Q3. Current or projected monthly active users (MAU)?"
                name="mauRange"
                value={data.mauRange}
                onChange={v => set('mauRange', v)}
                options={[
                  { value: 'pre_launch', label: 'Pre-launch / 0 users' },
                  { value: 'under_1k', label: 'Under 1,000' },
                  { value: '1k_10k', label: '1,000 – 10,000' },
                  { value: '10k_100k', label: '10,000 – 1 lakh' },
                  { value: 'above_1l', label: 'Above 1 lakh' },
                ]}
              />
            </>
          )}

          {step === 1 && (
            <>
              <RadioGroup
                label="Q4. Does your product hold customer funds at any point?"
                name="holdsFunds"
                value={data.holdsFunds}
                onChange={v => set('holdsFunds', v)}
                options={[
                  { value: 'yes_wallet', label: 'Yes — we maintain a customer wallet / float' },
                  { value: 'yes_escrow', label: 'Yes — funds pass through us in escrow / settlement' },
                  { value: 'no_passthrough', label: 'No — we are pure pass-through, no float' },
                  { value: 'no_saas', label: 'No — we are a SaaS / API layer, no money movement' },
                ]}
              />
              <TextareaField
                label="Q5. Name your partner bank or NBFC (if any). If none yet, write 'None'."
                placeholder="e.g. RBL Bank + Vivriti Capital as NBFC partner. Or: None yet, exploring."
                value={data.partnerBank}
                onChange={v => set('partnerBank', v)}
              />
              <RadioGroup
                label="Q6. How does settlement work in your product?"
                name="settlementModel"
                value={data.settlementModel}
                onChange={v => set('settlementModel', v)}
                options={[
                  { value: 'direct_bank', label: 'Directly from/to customer bank account' },
                  { value: 'via_partner', label: 'Via our partner bank / NBFC / PA' },
                  { value: 'upi_only', label: 'UPI-only, no other settlement rails' },
                  { value: 'not_applicable', label: 'Not applicable — no settlement in our product' },
                ]}
              />
            </>
          )}

          {step === 2 && (
            <>
              <RadioGroup
                label="Q7. What level of KYC do you perform on customers?"
                name="kycDepth"
                value={data.kycDepth}
                onChange={v => set('kycDepth', v)}
                options={[
                  { value: 'none', label: 'None / self-declared only' },
                  { value: 'aadhaar_otp', label: 'Aadhaar OTP / DigiLocker (eKYC)' },
                  { value: 'video_kyc', label: 'Video KYC (V-CIP)' },
                  { value: 'in_person', label: 'In-person / physical KYC' },
                  { value: 'partner_kyc', label: 'KYC done by our bank / NBFC partner — not us' },
                ]}
              />
              <RadioGroup
                label="Q8. Who owns and runs KYC compliance in your current setup?"
                name="kycOwner"
                value={data.kycOwner}
                onChange={v => set('kycOwner', v)}
                options={[
                  { value: 'we_own', label: 'We own it — our team, our process' },
                  { value: 'partner_owns', label: 'Our bank / NBFC partner owns it' },
                  { value: 'vendor', label: 'We use a KYC vendor (IDfy, CKYC, etc.)' },
                  { value: 'not_started', label: "We haven't built this yet" },
                ]}
              />
            </>
          )}

          {step === 3 && (
            <>
              <CheckGroup
                label="Q9. What categories of PII do you collect from customers?"
                options={[
                  { value: 'name_dob', label: 'Name, DOB, address' },
                  { value: 'id_docs', label: 'Government ID (Aadhaar, PAN, passport)' },
                  { value: 'financial', label: 'Bank statements, ITR, credit score' },
                  { value: 'biometric', label: 'Biometric data (face match, fingerprint)' },
                  { value: 'device_location', label: 'Device / location data' },
                  { value: 'none', label: 'We collect no PII directly' },
                ]}
                value={data.piiCollected}
                onChange={v => set('piiCollected', v)}
              />
              <RadioGroup
                label="Q10. Where is customer data stored?"
                name="dataStorage"
                value={data.dataStorage}
                onChange={v => set('dataStorage', v)}
                options={[
                  { value: 'india_cloud', label: 'India-based cloud (AWS Mumbai, GCP Mumbai, Azure India)' },
                  { value: 'us_cloud', label: 'US / EU cloud (no India region)' },
                  { value: 'partner_stores', label: 'Stored by our bank / NBFC partner — not us' },
                  { value: 'unsure', label: "I'm not sure where it lands" },
                ]}
              />
              <RadioGroup
                label="Q11. Do you share customer data with any third parties?"
                name="dataSharing"
                value={data.dataSharing}
                onChange={v => set('dataSharing', v)}
                options={[
                  { value: 'no', label: 'No third-party sharing' },
                  { value: 'vendors_only', label: 'Only to vendors under contract (KYC, analytics, etc.)' },
                  { value: 'partners', label: 'To lending / banking partners' },
                  { value: 'broad', label: 'Shared broadly (marketing partners, data aggregators)' },
                ]}
              />
            </>
          )}

          {step === 4 && (
            <>
              <RadioGroup
                label="Q12. Where does your product operate?"
                name="geography"
                value={data.geography}
                onChange={v => set('geography', v)}
                options={[
                  { value: 'india_only', label: 'India only — INR, Indian users, Indian banks' },
                  { value: 'cross_border_inward', label: 'Cross-border inward (remittances into India)' },
                  { value: 'cross_border_outward', label: 'Cross-border outward (INR out / FX)' },
                  { value: 'both', label: 'Both directions' },
                ]}
              />
              <RadioGroup
                label="Q13. Are you incorporated in or planning to operate from GIFT City (IFSCA jurisdiction)?"
                name="giftCity"
                value={data.giftCity}
                onChange={v => set('giftCity', v)}
                options={[
                  { value: 'yes', label: 'Yes — we are / plan to be IFSCA regulated' },
                  { value: 'exploring', label: 'Exploring it' },
                  { value: 'no', label: 'No — purely domestic RBI / SEBI scope' },
                ]}
              />
            </>
          )}

          {step === 5 && (
            <>
              <RadioGroup
                label="Q14. Do you currently have legal counsel with fintech / regulatory experience?"
                name="hasLegalCounsel"
                value={data.hasLegalCounsel}
                onChange={v => set('hasLegalCounsel', v)}
                options={[
                  { value: 'yes_retained', label: 'Yes — retained law firm with fintech practice' },
                  { value: 'yes_advisor', label: 'Yes — informal advisor / ex-regulator on network' },
                  { value: 'no', label: 'No dedicated legal support yet' },
                ]}
              />
              <RadioGroup
                label="Q15. Have you had any contact with a regulator (RBI, SEBI, IFSCA, FIU-IND) — formal or informal?"
                name="priorRegulatoryContact"
                value={data.priorRegulatoryContact}
                onChange={v => set('priorRegulatoryContact', v)}
                options={[
                  { value: 'formal', label: 'Yes — formal correspondence (letter, license application, sandbox)' },
                  { value: 'informal', label: 'Yes — informal meeting or presentation' },
                  { value: 'no', label: 'No contact yet' },
                ]}
              />
            </>
          )}
        </div>

        {/* Nav buttons */}
        <div className="flex justify-between mt-6">
          <button
            onClick={() => step > 0 ? setStep(s => s - 1) : undefined}
            className={`flex items-center gap-2 px-5 py-3 rounded-lg text-sm font-medium transition-colors ${step === 0 ? 'opacity-0 pointer-events-none' : 'text-zinc-400 hover:text-zinc-200 border border-zinc-700 hover:border-zinc-600'}`}
          >
            <ArrowLeft className="w-4 h-4" />
            Back
          </button>

          {step < STEPS.length - 1 ? (
            <button
              onClick={() => setStep(s => s + 1)}
              disabled={!stepValid()}
              className="flex items-center gap-2 bg-emerald-500 hover:bg-emerald-400 disabled:bg-zinc-700 disabled:text-zinc-500 text-zinc-950 font-semibold px-6 py-3 rounded-lg text-sm transition-colors"
            >
              Next
              <ArrowRight className="w-4 h-4" />
            </button>
          ) : (
            <button
              onClick={handleSubmit}
              disabled={!stepValid() || loading}
              className="flex items-center gap-2 bg-emerald-500 hover:bg-emerald-400 disabled:bg-zinc-700 disabled:text-zinc-500 text-zinc-950 font-semibold px-6 py-3 rounded-lg text-sm transition-colors"
            >
              {loading ? 'Generating…' : 'Generate my scorecard'}
              <ArrowRight className="w-4 h-4" />
            </button>
          )}
        </div>
      </div>
    </div>
  )
}
