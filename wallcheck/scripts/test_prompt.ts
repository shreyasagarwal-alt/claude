#!/usr/bin/env tsx
/**
 * Test the Gemini prompt against all eval fixtures.
 * Run: GEMINI_API_KEY=your_key tsx scripts/test_prompt.ts
 */
import { GoogleGenAI } from '@google/genai'
import { readFileSync, readdirSync } from 'fs'
import { join } from 'path'
import 'dotenv/config'
import { buildPrompt } from '../api/prompt'
import type { IntakeData } from '../api/types'

const ai = new GoogleGenAI({ apiKey: process.env.GEMINI_API_KEY! })

async function runFixture(name: string, intake: IntakeData) {
  console.log(`\n=== ${name} ===`)
  const prompt = buildPrompt(intake)

  const response = await ai.models.generateContent({
    model: 'gemini-2.5-flash',
    contents: prompt,
    config: { responseMimeType: 'application/json', temperature: 0.2 },
  })

  const raw = response.text ?? ''
  try {
    const clean = raw.replace(/^```json\s*/i, '').replace(/```\s*$/, '').trim()
    const parsed = JSON.parse(clean)
    const highCount = parsed.sections?.flatMap((s: { items: { severity: string }[] }) => s.items).filter((i: { severity: string }) => i.severity === 'high').length
    const medCount = parsed.sections?.flatMap((s: { items: { severity: string }[] }) => s.items).filter((i: { severity: string }) => i.severity === 'medium').length
    console.log(`Overall risk: ${parsed.overallRisk}`)
    console.log(`Summary: ${parsed.summary}`)
    console.log(`Gaps: ${highCount} high, ${medCount} medium`)
    console.log(`Sections: ${parsed.sections?.map((s: { title: string }) => s.title).join(', ')}`)
    console.log('JSON: VALID')
  } catch {
    console.log('JSON: INVALID')
    console.log(raw.slice(0, 500))
  }
}

async function main() {
  const fixtureDir = join(import.meta.dirname, '../eval/fixtures')
  const files = readdirSync(fixtureDir).filter(f => f.endsWith('.json'))

  for (const file of files) {
    const intake = JSON.parse(readFileSync(join(fixtureDir, file), 'utf-8')) as IntakeData
    await runFixture(file.replace('.json', ''), intake)
  }
}

main().catch(console.error)
