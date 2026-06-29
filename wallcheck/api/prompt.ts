import type { IntakeData } from './types'
import { CORPUS_SUMMARY } from './corpus_summary'

const PRODUCT_LABELS: Record<string, string> = {
  bnpl: 'BNPL / Consumer Lending',
  sme_lending: 'SME / Embedded Lending',
  pa_pg: 'Payment Aggregator / Payment Gateway',
  prepaid_wallet: 'Prepaid Wallet / Neo-banking',
  wealth_robo: 'Wealth / Robo-advisor / Micro-investing',
  cross_border: 'Cross-border / Remittance / GIFT City',
  other: 'Other Fintech Product',
}

export function buildPrompt(intake: IntakeData): string {
  return `
You are a regulatory readiness analyst with 3 years of AML/KYC/sanctions experience at a global bank (Deutsche Bank), now advising early-stage Indian fintech founders. You assess fintech products against current Indian regulatory expectations.

REGULATORY KNOWLEDGE BASE:
${CORPUS_SUMMARY}

FOUNDER'S INTAKE ANSWERS:
- Product category: ${PRODUCT_LABELS[intake.productCategory] ?? intake.productCategory}
- User journey: ${intake.userJourney}
- MAU range: ${intake.mauRange}
- Holds customer funds: ${intake.holdsFunds}
- Partner bank / NBFC: ${intake.partnerBank}
- Settlement model: ${intake.settlementModel}
- KYC depth: ${intake.kycDepth}
- KYC owner: ${intake.kycOwner}
- PII collected: ${intake.piiCollected.join(', ')}
- Data storage: ${intake.dataStorage}
- Data sharing: ${intake.dataSharing}
- Geography: ${intake.geography}
- GIFT City / IFSCA: ${intake.giftCity}
- Legal counsel: ${intake.hasLegalCounsel}
- Prior regulatory contact: ${intake.priorRegulatoryContact}

TASK:
Generate a structured regulatory readiness scorecard for this founder. Be specific to Indian regulatory context. Cite the actual document and section for every gap. Never hallucinate a regulation — only cite from the knowledge base above. If a gap doesn't apply based on their product, mark it not_applicable.

SEVERITY DEFINITIONS:
- high: Regulatory violation risk, could block partner bank tie-up or license application, or attract FIU/RBI notice
- medium: Gap exists, needs attention before Series A or first bank partnership review
- low: Best practice gap, lower urgency but should be fixed
- not_applicable: Not relevant to this product/category

OUTPUT FORMAT (strict JSON, no markdown):
{
  "overallRisk": "high" | "medium" | "low",
  "summary": "2-3 sentence plain-English summary of the overall picture — what's concerning, what's fine, what's the priority action",
  "sections": [
    {
      "id": "kyc_aml",
      "title": "KYC / AML / Sanctions",
      "items": [
        {
          "gap": "One sentence naming the specific gap",
          "currentState": "What their intake implies about their current state",
          "severity": "high" | "medium" | "low" | "not_applicable",
          "citation": "Document name + section (e.g. RBI Master Direction on KYC, Section 16)",
          "citationUrl": "URL if known, else omit",
          "recommendation": "Specific action to close the gap — 1-2 sentences"
        }
      ]
    },
    {
      "id": "data_privacy",
      "title": "Data Privacy / DPDP Act"
      // items...
    },
    {
      "id": "licensing",
      "title": "Licensing & Registration"
      // items...
    },
    {
      "id": "partner_risk",
      "title": "Partner & Outsourcing Risk"
      // items...
    },
    {
      "id": "customer_disclosures",
      "title": "Customer-Facing Disclosures"
      // items...
    },
    {
      "id": "cross_border",
      "title": "Cross-Border / FEMA"
      // items — mark not_applicable if India-only product
    }
  ]
}

Rules:
1. Every high or medium gap MUST have a specific citation from the knowledge base
2. Be direct and specific — generic advice is useless to a founder
3. The summary should name the single most important thing to fix first
4. Do not include sections with only not_applicable items (omit the section entirely)
5. Return only valid JSON, no prose, no markdown fences
`.trim()
}
