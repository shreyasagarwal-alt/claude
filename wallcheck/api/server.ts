import express from 'express'
import cors from 'cors'
import { v4 as uuidv4 } from 'uuid'
import { GoogleGenAI } from '@google/genai'
import 'dotenv/config'
import type { IntakeData, Scorecard } from './types'
import { buildPrompt } from './prompt'

const app = express()
app.use(cors())
app.use(express.json())

const ai = new GoogleGenAI({ apiKey: process.env.GEMINI_API_KEY! })

// In-memory store for dev. Replace with Firestore for prod.
const store = new Map<string, Scorecard>()

app.post('/api/generate-scorecard', async (req, res) => {
  const intake: IntakeData = req.body
  const prompt = buildPrompt(intake)

  try {
    const response = await ai.models.generateContent({
      model: 'gemini-2.5-flash',
      contents: prompt,
      config: {
        responseMimeType: 'application/json',
        temperature: 0.2,
      },
    })

    const raw = response.text ?? ''
    let parsed: Omit<Scorecard, 'id' | 'createdAt' | 'intake'>

    try {
      // Strip markdown fences if present
      const clean = raw.replace(/^```json\s*/i, '').replace(/```\s*$/, '').trim()
      parsed = JSON.parse(clean)
    } catch {
      return res.status(500).json({ error: 'Failed to parse model response', raw })
    }

    const id = uuidv4()
    const scorecard: Scorecard = { id, createdAt: new Date().toISOString(), intake, ...parsed }
    store.set(id, scorecard)

    return res.json({ id, scorecard })
  } catch (err: unknown) {
    console.error(err)
    return res.status(500).json({ error: 'Generation failed', detail: String(err) })
  }
})

app.get('/api/scorecard/:id', (req, res) => {
  const scorecard = store.get(req.params.id)
  if (!scorecard) return res.status(404).json({ error: 'Not found' })
  return res.json(scorecard)
})

const PORT = process.env.PORT ?? 3001
app.listen(PORT, () => console.log(`Wallcheck API running on port ${PORT}`))
