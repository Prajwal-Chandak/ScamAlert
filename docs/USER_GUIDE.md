# ScamAlert User Guide

## 1. Threat Checker (Web `/checker` & Mobile **Checker** Tab)
- **SMS / Message Scan:** Paste any suspicious WhatsApp/SMS text (including Hinglish or urgency prompts) to inspect the composite 0–100 risk score, `SAFE`/`SUSPICIOUS`/`HIGH_RISK` verdict, explainable token signals, and actionable precautions.
- **URL Scan:** Enter a link (`http://...` or `https://...`) to run structural phishing checks plus Google Safe Browsing & abuse.ch URLhaus intelligence (alongside clear **Evidence Completeness** badges showing which providers responded).
- **Phone / Screenshot Scan:** Validate phone numbers against community indicators or upload a screenshot image (uses Tesseract OCR when installed on the server, returning honest `INCONCLUSIVE` guidance if unreadable).
- **Android Quick Share:** From WhatsApp, SMS, or Gmail on Android, tap **Share -> ScamAlert** to inspect suspicious messages in one tap.

## 2. Early Warning Alerts & Subscriptions (Web `/alerts` & Mobile **Alerts** Tab)
- Browse verified advisories pushed in real time over Server-Sent Events (Web) and notifications (Mobile).
- Customize subscribed scam categories (`upi_fraud`, `electricity_bill`, `phishing`, `job_scam`, `loan_blackmail`, `investment_ponzi`), target region, minimum severity tier, and quiet hours (critical alerts override quiet hours).

## 3. Community Reporting & Campaign Knowledge Graph
- Lodge incident reports (optionally anonymous) with financial loss and IOCs (`url`, `phone`, `upi_id`).
- Explore linked scam syndicates in **Campaign Explorer** (`/campaigns`) rendered with Cytoscape.js graphs and human-verified node links.

## 4. Official Fraud Victim Action (India)
ScamAlert is an independent community intelligence tool and **not a government portal**. If you have suffered financial loss, immediately call **1930** (National Cyber Crime Helpline) and lodge an official complaint at **`cybercrime.gov.in`**.
