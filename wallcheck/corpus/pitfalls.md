# Wallcheck — Operator Pitfalls (Personal Knowledge, Anonymised)

Drawn from 3 years at Deutsche Bank in AML/KYC/sanctions, and advisory conversations with Indian fintech founders. All examples anonymised.

---

## KYC / AML Pitfalls

1. **eKYC OTP scale cliff** — A BNPL startup at 80,000 users hit an invisible wall: all customers onboarded via Aadhaar OTP eKYC had a ₹1 lakh aggregate credit limit per the KYC MD. No upgrade path was built. They had to retrofit V-CIP mid-scale — 3 months of engineering pause.

2. **CKYC non-compliance** — RBI requires all new accounts to be registered in Central KYC Registry (CKYCR). Most startups skip this because the NBFC partner assumes they'll do it and vice versa. FIU audits flag this immediately.

3. **PEP screening absent** — Politically Exposed Persons screening is mandatory under AML programmes. Startups often use a KYC vendor for identity but skip PEP/sanctions screening. This creates an AML programme gap — not just a vendor gap.

4. **STR trigger not defined** — No written criteria for what triggers a Suspicious Transaction Report to FIU-IND. "We'll know it when we see it" is not a programme. FIU-IND expects a written typologies-based STR policy.

5. **Partner assumes your PMLA** — Fintech assumes NBFC partner handles all PMLA compliance. If the fintech controls loan origination or underwriting decisions, FIU-IND may treat them as an independent reporting entity. Get a written opinion on this early.

6. **Transaction monitoring absent at launch** — Day-1 rule: have a basic rule set even if manual. "We'll add it once we have volume" is a compliance control gap, not a growth optimisation.

---

## Data / DPDP Pitfalls

7. **Bundled T&C consent** — A neo-banking startup had one "I agree to T&Cs and privacy policy" checkbox covering 12 different data processing purposes. DPDP Section 6 requires separate, specific consent per purpose. Not a fine risk today (DPDP Board not yet constituted) but will require a retroactive re-consent exercise.

8. **US-region cloud for payment data** — RBI's 2018 circular on payment data localisation requires payment data to be stored in India. AWS us-east-1 or GCP us-central is non-compliant for a PA or NBFC-partner with card data. Easy fix: switch to AWS Mumbai / GCP Mumbai. Surprisingly common mistake.

9. **KYC data shared with analytics vendor** — A lending startup shared full PAN + Aadhaar reference numbers with their analytics vendor for cohort analysis. KYC data sharing requires explicit contractual controls and is restricted under the KYC MD. Anonymise before sharing.

10. **Device data overreach** — Loan app requesting SMS, contacts, photos at onboarding screen. RBI Digital Lending Guidelines para 7 explicitly prohibits blanket device data access. This is an app-store-level risk (Google removed several Indian loan apps) plus regulatory risk.

---

## Lending-Specific Pitfalls

11. **Wallet disbursal** — BNPL startup disbursed loan to internal wallet, user then "spends" from wallet at merchant. RBI Digital Lending Guidelines para 3 requires disbursement directly to borrower's bank account. This is a clear violation.

12. **KFS not shown pre-disbursement** — Key Fact Statement (all-in APR, processing fee, late payment charges, cooling-off period) must be displayed and acknowledged by the borrower before disbursement. Many apps show this only in settings or T&Cs.

13. **FLDG side letter** — Informal agreement where fintech covers first 5% of NBFC losses via escrow — structured to look like a "service agreement." RBI is aware of these structures. Must be a proper First Loss Default Guarantee per RBI guidelines, not an informal side letter.

14. **No cooling-off mechanism** — Borrower has the right to cancel a digital loan within the look-up period without penalty. Most BNPL apps have no technical implementation of this.

---

## PA/PG Pitfalls

15. **Float in operating account** — PA collected merchant payments into company's operating current account, not a designated escrow at a scheduled bank. RBI PA MD Section 8 mandates a dedicated escrow account. This means merchant funds are commingled with company funds — both a regulatory and insolvency risk.

16. **Merchant KYC skipped** — "Merchants sign up in 10 minutes" is a red flag. PA MD requires KYC of merchants; high-risk merchant categories (gaming, adult, pharma) need enhanced due diligence.

17. **PA authorisation not obtained** — Most common. "We're just the tech layer" — but if the company's accounts touch settlement, they need RBI PA authorisation. RBI has issued show-cause notices to several startups for operating as unauthorised PAs.

---

## Cross-Border / FEMA Pitfalls

18. **Remittance without MTSS tie-up** — Startup offered inward remittance app without being an authorised MTSS agent (or tying up with one). Only RBI-authorised MTSS principal agents can receive inward remittances from overseas. The startup was operating illegally for 6 months before discovering this.

19. **Stablecoin settlement pitch** — Founders exploring USDC/USDT as cross-border settlement rail. RBI has not authorised any VA-based cross-border settlement. Framing it as "just a technical bridge" doesn't change the regulatory position.

---

## Licensing / Registration Pitfalls

20. **SEBI IA registration assumed unnecessary** — "We give portfolio suggestions based on goals, not specific recommendations." SEBI's view: if it's personalised and for consideration (trail commission counts), it's investment advice. Multiple platforms have received SEBI notices.

21. **Prepaid wallet PPI licence** — Issuing a wallet with stored value requires PPI (Prepaid Payment Instrument) authorisation from RBI. "It's loyalty points" or "it's cashback" doesn't exempt you if it's redeemable for value.

22. **Account Aggregator compliance** — Startups accessing financial data via account aggregators must be registered as FIPs (Financial Information Providers) or FIUs (Financial Information Users) under RBI AA framework. Using a scraping approach instead is non-compliant.
