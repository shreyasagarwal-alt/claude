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
  productCategory: string;
  userJourney: string;
  mauRange: string;
  holdsFunds: string;
  partnerBank: string;
  settlementModel: string;
  kycDepth: string;
  kycOwner: string;
  piiCollected: string[];
  dataStorage: string;
  dataSharing: string;
  geography: string;
  giftCity: string;
  hasLegalCounsel: string;
  priorRegulatoryContact: string;
}
