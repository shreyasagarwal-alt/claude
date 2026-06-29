export const CORPUS_SUMMARY = `
=== RBI MASTER DIRECTION ON KYC (Updated 2023) ===
Issuer: Reserve Bank of India
Key sections relevant to fintech:
- Section 3: All Regulated Entities (REs) must implement KYC policies. REs include banks, NBFCs, payment system operators.
- Section 10: Customer Due Diligence (CDD) — minimum: name, address, identity verification. Enhanced Due Diligence (EDD) required for high-risk customers.
- Section 16: Aadhaar-based eKYC permitted for onboarding; Aadhaar OTP eKYC has transaction and balance limits unless upgraded to V-CIP.
- Section 18: Video-based Customer Identification Process (V-CIP) permitted as full KYC equivalent.
- Section 27: Periodic KYC updation — low risk every 10 years, medium every 8, high every 2.
- Section 35: Small accounts (opened without full KYC) have aggregate credit limit of ₹1 lakh/year and balance cap of ₹50,000.
- Section 52: CKYCR — all new accounts must be registered in Central KYC Registry.
- Section 56: Fintech lending platforms acting as agents of NBFCs must ensure borrowers go through full KYC of the NBFC, not just the platform.
- Key pitfall: eKYC via Aadhaar OTP does NOT suffice for opening savings accounts at banks; it's only valid for wallets and small credit products under limits. V-CIP is needed for full-KYC-equivalent accounts.

=== RBI MASTER DIRECTION ON PAYMENT AGGREGATORS AND PAYMENT GATEWAYS (2020, updated 2023) ===
Issuer: Reserve Bank of India
- Section 4: Any entity facilitating online payment aggregation must be authorised by RBI as a PA. "Facilitating" includes technical routing if you touch settlement.
- Section 6: Minimum net worth — ₹15 crore at authorisation, ₹25 crore by March 2023, ₹25 crore minimum ongoing.
- Section 8: Escrow account mandatory at a scheduled commercial bank for all PA settlement funds. Funds cannot be co-mingled with own funds.
- Section 13: Merchant onboarding — KYC of merchants required; PA must maintain merchant due diligence records.
- Section 15: PA must implement transaction monitoring and report suspicious transactions to FIU-IND.
- Section 17: PAs cannot hold payment data beyond what is needed for the transaction; tokenisation required for card data storage.
- Key pitfall: "We're just a tech layer" does not exempt a company from PA authorisation if money flows through accounts they control or if they determine settlement.

=== RBI DIGITAL LENDING GUIDELINES (2022) ===
Issuer: Reserve Bank of India
- Paragraph 3: Loan disbursements must happen directly to borrower's bank account; disbursement to a Lending Service Provider (LSP) wallet or pass-through is prohibited.
- Paragraph 5: All-inclusive APR (Annual Percentage Rate) must be disclosed to borrowers upfront in a Key Fact Statement (KFS).
- Paragraph 7: Borrower consent required for each access to device data, location, contacts. Apps cannot have blanket permissions.
- Paragraph 9: First Loss Default Guarantee (FLDG) arrangements must be structured per RBI guidelines — informal risk-sharing between fintech and NBFC is non-compliant.
- Paragraph 11: Grievance redressal officer must be named; complaints must be resolved within 30 days; nodal officer details on the app/website.
- Paragraph 13: Cooling-off period — borrower has right to cancel loan within look-up period without penalty.
- Key pitfall: Many BNPL and embedded lending startups disburse to their own app wallet first, then to the user — this is explicitly prohibited.

=== DPDP ACT 2023 (Digital Personal Data Protection Act) ===
Issuer: Parliament of India (effective date and rules pending as of 2024)
- Section 4: Lawful basis for processing personal data — consent (notice + consent) or "legitimate uses" (employment, State functions).
- Section 5: Notice to data principals must be clear, itemised, in plain language. Must name each purpose. No bundled consent.
- Section 6: Consent must be free, specific, informed, unconditional. Separate consent for each purpose. Cannot be bundled into T&Cs.
- Section 7: Legitimate uses — employers processing employee data, entities processing data for subsidies/services/licenses from State.
- Section 9: Special obligations for children's data (under 18): verifiable parental consent, no tracking or targeted advertising.
- Section 10: Significant Data Fiduciaries (SDFs) — entities with large data volumes designated by Central Government; must appoint Data Auditor, DPIA mandatory.
- Section 13: Data principal rights — right to access, right to correct, right to erase, right to grievance redressal, right to nominate.
- Section 17: Data localisation — rules pending; DPDP Act does NOT explicitly mandate localisation (unlike the PDP Bill 2019), but sectoral rules (RBI, IRDAI) do.
- Section 24: Data Protection Board — adjudicates complaints; penalties up to ₹250 crore per violation category.
- Key pitfall: RBI already mandates that payment system data be stored in India (2018 circular). DPDP Act adds a consent layer on top. Many startups meet RBI storage rules but fail the DPDP consent mechanism.

=== FEMA (FOREIGN EXCHANGE MANAGEMENT ACT) — BASICS FOR FINTECH ===
Issuer: Ministry of Finance / RBI
- AD Category I banks only can deal in foreign exchange as principals. Fintechs must route cross-border via an AD Cat I bank.
- MTSS (Money Transfer Service Scheme): Only RBI-authorised Indian agents under MTSS can receive inward remittances from overseas MTOs. Fintech must tie up with an MTSS principal agent.
- ODI (Overseas Direct Investment) / FDI rules apply to GIFT City structures; specific IFSCA regulations govern IFSC entities.
- Outward remittances from India by residents: must flow through AD Cat I banks; LRS (Liberalised Remittance Scheme) cap ₹7 lakh / year for individuals; TCS at source.
- Key pitfall: Stablecoin / crypto-settled remittances remain in a regulatory grey zone; RBI has not authorised any virtual asset-based cross-border settlement mechanism.

=== FIU-IND / PMLA (PREVENTION OF MONEY LAUNDERING ACT) ===
Issuer: Financial Intelligence Unit — India
- Reporting entities under PMLA include: banks, NBFCs, payment system operators, certain prepaid instrument issuers.
- Obligations: Customer due diligence (mirrors KYC MD), record-keeping (10 years), suspicious transaction reporting (STR to FIU-IND within 7 days of suspicion), Cash Transaction Reports (CTR) for cash > ₹10 lakh.
- STR filing: Suspicion is the trigger, not confirmation. Filing in doubt is encouraged; non-filing is an offence.
- Fintechs operating as tech layer for NBFCs: if they make credit or AML decisions, they may be treated as reporting entities themselves.
- AML Programme minimum elements: written policies, AML officer designation, staff training, independent audit.
- Key pitfall: Many early-stage fintechs assume the NBFC partner handles all PMLA obligations. If the fintech controls onboarding decisions or originates transactions, it may independently qualify as a reporting entity.

=== SEBI INVESTMENT ADVISER REGULATIONS (IA Regulations 2013, amended 2020) ===
Issuer: Securities and Exchange Board of India
- Regulation 3: Any person giving investment advice for consideration must register as an Investment Adviser (IA) with SEBI.
- Regulation 3(1)(e): Robo-advisors and algorithm-based investment advice platforms are IA-regulated.
- Regulation 6: Minimum qualification — postgraduate in finance/economics or 5-year finance experience. For entities, key personnel must qualify.
- Regulation 13: Fiduciary duty — IA must act in client's best interest; must not have conflicts (no product distribution by an IA to same client).
- Regulation 15: Investor charter and disclosure of all fees, conflicts, and grievance mechanism.
- Regulation 21: Net worth — individuals ₹5 lakh, non-individuals (companies) ₹50 lakh.
- Key pitfall: "We're just giving information, not advice" is almost never true if the output is personalised to a user's goals, risk profile, or portfolio.

=== IFSCA — GIFT CITY FRAMEWORK (HIGH LEVEL) ===
Issuer: International Financial Services Centres Authority
- IFSCA has consolidated regulation for banking, insurance, capital markets, and fintech in GIFT IFSC.
- IFSCA FinTech Regulatory Sandbox: allows testing of innovative products without full regulatory compliance for limited period.
- Key licences in GIFT City relevant to fintechs: IFSC Banking Unit (IBU), Fund Management Entity (FME), IFSC Broker-Dealer.
- Cross-border: GIFT City entities deal in foreign currency; INR dealing is restricted.
- Key pitfall: A company incorporated in GIFT City but primarily serving India-resident customers may still be subject to RBI/SEBI regulations on the India-side of the business.

=== COMMON FINTECH PITFALLS (from operator experience) ===
1. Wallet disbursal: Disbursing loan to own wallet first, then to user — prohibited per Digital Lending Guidelines.
2. eKYC limits not tracked: Aadhaar OTP eKYC customers have ₹1 lakh credit limit; startups hit this at scale without upgrade path.
3. No STR process: Founders assume the partner bank reports; PMLA may require the fintech itself to report if it originates transactions.
4. CKYC not done: KYC data not uploaded to CKYCR — this is an RBI requirement for all new accounts.
5. Consent bundled in T&Cs: DPDP requires separate, specific consent per purpose — bundling in one T&C click is non-compliant.
6. Device permission overreach: Loan apps requesting contacts, SMS, photos — explicitly prohibited by Digital Lending Guidelines unless justified.
7. KFS not shown pre-disbursement: Key Fact Statement (APR, fees, charges) must be shown and acknowledged before disbursement.
8. FLDG informal arrangement: Risk-sharing side letters between fintech and NBFC outside structured FLDG framework attract RBI scrutiny.
9. No cooling-off clause: Digital lending requires a look-up period; borrower must be able to cancel without penalty.
10. PA authorisation assumed unnecessary: "Tech layer" fintechs that touch merchant settlement balances often need PA authorisation.
11. Data stored in US cloud: RBI requires payment data to be stored in India. Many startups default to US-region AWS/GCP.
12. No AML programme document: Regulators expect a written AML policy, designated AML officer, and training programme even at seed stage.
`.trim()
