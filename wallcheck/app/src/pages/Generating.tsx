import { useEffect, useState } from 'react'
import { useNavigate, useLocation } from 'react-router-dom'
import { Shield } from 'lucide-react'

const MESSAGES = [
  'Reading your product description…',
  'Checking RBI Master Directions on KYC…',
  'Reviewing DPDP Act data handling requirements…',
  'Assessing AML / FIU-IND obligations…',
  'Checking SEBI / FEMA applicability…',
  'Mapping your gaps to severity levels…',
  'Drafting your scorecard…',
]

export default function Generating() {
  const [msgIndex, setMsgIndex] = useState(0)
  const [dots, setDots] = useState('')
  const navigate = useNavigate()
  const location = useLocation()

  useEffect(() => {
    const interval = setInterval(() => {
      setMsgIndex(i => (i + 1) % MESSAGES.length)
    }, 4000)
    return () => clearInterval(interval)
  }, [])

  useEffect(() => {
    const dotInterval = setInterval(() => {
      setDots(d => d.length >= 3 ? '' : d + '.')
    }, 400)
    return () => clearInterval(dotInterval)
  }, [])

  useEffect(() => {
    const intake = location.state?.intake
    if (!intake) return
    const run = async () => {
      try {
        const res = await fetch('/api/generate-scorecard', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(intake),
        })
        const { id } = await res.json()
        navigate(`/scorecard/${id}`)
      } catch (e) {
        console.error(e)
        navigate('/')
      }
    }
    run()
  }, [])

  return (
    <div className="min-h-screen bg-zinc-950 flex flex-col items-center justify-center text-zinc-100">
      <Shield className="w-10 h-10 text-emerald-400 mb-6 animate-pulse" />
      <h2 className="text-xl font-semibold mb-3">Building your scorecard</h2>
      <p className="text-sm text-zinc-500 min-h-[20px]">{MESSAGES[msgIndex]}{dots}</p>
      <p className="text-xs text-zinc-700 mt-8">This usually takes 30–60 seconds.</p>
    </div>
  )
}
