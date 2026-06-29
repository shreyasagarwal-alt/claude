export type Severity = 'high' | 'medium' | 'low' | 'not_applicable';

export interface ScorecardItem {
  gap: string;
  currentState: string;
  severity: Severity;
  citation: string;
  citationUrl?: string;
  recommendation: string;
}

export interface ScorecardSection {
  id: string;
  title: string;
  items: ScorecardItem[];
}

export interface Scorecard {
  id: string;
  createdAt: string;
  intake: IntakeData;
  overallRisk: Severity;
  summary: string;
  sections: ScorecardSection[];
}

export interface IntakeData {
  // Product (Q1-3)
  productCategory: string;
  userJourney: string;
  mauRange: string;
  // Money flows (Q4-6)
  holdsFunds: string;
  partnerBank: string;
  settlementModel: string;
  // KYC (Q7-8)
  kycDepth: string;
  kycOwner: string;
  // Data (Q9-11)
  piiCollected: string[];
  dataStorage: string;
  dataSharing: string;
  // Geography (Q12-13)
  geography: string;
  giftCity: string;
  // Posture (Q14-15)
  hasLegalCounsel: string;
  priorRegulatoryContact: string;
}
