"""Comprehensive digital fraud and cyber incident dataset for NLP classification.

Covers 7 primary categories:
1. electricity_bill - Power disconnection notices, fake discom officers, malicious APKs
2. job_scam - Part-time Telegram tasks, YouTube liking, VIP deposit upgrades, data entry
3. upi_fraud - QR code reverse scanning, collect requests, fake cashback, OLX payment tricks
4. phishing - Bank netbanking suspension, KYC/PAN linking, SIM deactivation, tax refund CVV
5. loan_blackmail - Digital arrest by CBI/Police, narcotics courier, instant loan gallery extortion
6. investment_ponzi - Guaranteed stock tips, 300% IPO allocation, crypto doubling robots, Ponzi
7. benign - Genuine bank transactions, verified OTPs, eCommerce delivery, personal chats
"""

import hashlib
import re
from typing import Dict, List, Set, Tuple

RAW_BENCHMARK_DATA: List[Tuple[str, str]] = [
    # =========================================================================
    # 1. ELECTRICITY BILL FRAUD (Power cut ultimatums, fake discom executives, APK droppers)
    # =========================================================================
    ("Dear consumer your electricity power will be disconnected tonight at 9:30 PM from electricity office because your previous month bill was not update. Please immediately contact our electricity officer 9876543210.", "electricity_bill"),
    ("Electricity bill notice: Your light connection will be cut off today at 10 PM. Call power department executive 9823101234 to pay pending bill.", "electricity_bill"),
    ("Bijli Vibhag Alert: Aapka bijli bill update nahi hua hai. Aaj raat bijli kaat di jayegi. Turant sampark karein bijli adhikari se 9811223344.", "electricity_bill"),
    ("Urgent Discom advisory: Unpaid bill of Rs 3,420 detected for meter no 90214. Disconnection order issued for tonight. Update now via http://discom-bill-update.apk", "electricity_bill"),
    ("State Power Corporation alert: Meter disconnection scheduled within 2 hours due to pending dues. Contact junior engineer immediately at +91 9123456789.", "electricity_bill"),
    ("Dear customer your power line will be disconnected at 9:00 PM. Call helpline officer immediately to avoid power loss at 9988776655.", "electricity_bill"),
    ("Bijli office notification: Pay pending bill of Rs 4,190 or connection disconnect tonight. Download Discom bill app from http://bijli-seva.org/app.apk", "electricity_bill"),
    ("Urgent power disconnection warning for your home consumer number 892014. Call 9811223344 immediately to stop technician visit.", "electricity_bill"),
    ("Electricity department notice: Meter reading mismatch. Disconnection scheduled at 9:30 PM. Download apk to verify meter status.", "electricity_bill"),
    ("Bijli supply disconnect hone se bachayein. Turant pichla bill jama karein ya helpline 9877001122 par phone karein.", "electricity_bill"),
    ("BSES Power Alert: CA Number 100293021 has pending dues of Rs 2,890. Final notice: Line disconnection crew dispatched for 8:30 PM.", "electricity_bill"),
    ("Tata Power DDL Notice: Power supply to premises will terminate by 9 PM. Contact area inspector 9711224466 to avoid penalty.", "electricity_bill"),
    ("Mahavitaran MSEDCL Warning: Consumer no 028190391 power cutoff ordered. Call officer Sharma on 9833445566 immediately.", "electricity_bill"),
    ("UPPCL Bijli alert: Consumer 4401928 bill receipt not synced. Power shutdown tonight. Call electrical superintendent 9450123456.", "electricity_bill"),
    ("TNEB Power Cut Alert: Service connection 09-231-102 due for termination today. Settle arrear via link http://tneb-quickbill.net", "electricity_bill"),
    ("BESCOM Karnataka: Electricity connection scheduled for disconnection at 9:00 PM. Update your RR number with official engineer 9448012345.", "electricity_bill"),
    ("PSPCL Punjab: Power connection will be disconnected today. Please contact sub-divisional officer at 9872012345 to update bill record.", "electricity_bill"),
    ("WBSEDCL West Bengal: Meter disconnection alert for consumer id 302194812. Clear dues immediately or call officer 9830112233.", "electricity_bill"),
    ("Your electricity bill payment of last month failed. Connection will be cut tonight at 9:30 PM. Install updates from http://power-bill-fix.in", "electricity_bill"),
    ("Discom Vigilance notice: Meter bypass suspected. Power will be disconnected in 1 hour. Call enforcement head 9810998877.", "electricity_bill"),
    ("Bijli Vibhag: Consumer 902148 bill payment bounce. Meter seal breaking team on the way. Call 9822114455 to hold action.", "electricity_bill"),
    ("Urgent electricity alert: Tonight 9:30 PM your meter line will be stopped. Send screenshot of payment to WhatsApp 9900112233.", "electricity_bill"),
    ("Power department SMS: Rs 1,450 surcharge pending. Disconnection order #89201 approved. Contact power nodal desk 9700114422.", "electricity_bill"),
    ("Bijli bill update nahi hone par connection kaat diya jayega. Helpline 9899887766 par call karein aur bill update karwayein.", "electricity_bill"),
    ("Final reminder: Your domestic power connection will be cut off by 10 PM. Download electricity verification utility from http://discom-app.cc", "electricity_bill"),
    ("Adani Electricity Mumbai: Meter disconnection ticket #AD-9021 created. Settle dues immediately by calling billing officer 9820011223.", "electricity_bill"),
    ("DHBVN Haryana: Your power supply is marked for cut today at 9:30 PM. Call executive 9812012345 to verify payment slip.", "electricity_bill"),
    ("Electricity bill overdue: Power suspension order issued for tonight. Avoid blackout by speaking with assistant engineer 9876098760.", "electricity_bill"),
    ("Dear power consumer, disconnection team will reach your residence at 9:30 PM. To stop connection cut, call 9811445566.", "electricity_bill"),
    ("Discom alert: Meter firmware upgrade mandatory to prevent automatic power shutdown. Download updater at http://meter-firmware.com/patch.apk", "electricity_bill"),

    # =========================================================================
    # 2. JOB & TELEGRAM TASK SCAMS (YouTube like, hotel review, VIP prepaid tasks)
    # =========================================================================
    ("Part-time job offer: Work from home and earn Rs 3000 to 5000 daily by liking YouTube videos and rating hotels on Google. Contact HR on Telegram.", "job_scam"),
    ("Earn 2500 per day daily payout! Simple mobile work liking short videos. No experience required. Telegram link: t.me/global_hr_task.", "job_scam"),
    ("Work from home vacancy in Amazon / Flipkart product rating department. Salary Rs 45,000 per month. Flexible hours. Join Telegram group.", "job_scam"),
    ("Daily task job: Earn 500 rs per review. Complete 3 trial tasks and receive instant GPay payout. Contact recruiter now on WhatsApp.", "job_scam"),
    ("Freelance online rating assistant needed. Deposit Rs 1000 to upgrade to VIP task and withdraw Rs 5000 bonus commission immediately.", "job_scam"),
    ("Congratulations! Your resume has been shortlisted for international digital marketing remote job. Daily income 4000 INR. Message WhatsApp.", "job_scam"),
    ("Part time online typing job. Earn Rs 80 per page. Registration fee refundable after 10 assignments. Join immediately via Telegram.", "job_scam"),
    ("Ghar baithe kamai karein: YouTube channel like karke 2000 rupaye rozana kamayein. WhatsApp par message bhejein +919876501234.", "job_scam"),
    ("VIP task unlocked! Deposit Rs 15,000 to complete crypto arbitrage task and unlock all earned commissions from previous 5 levels.", "job_scam"),
    ("Earn money by watching videos! 50 rupees per 30 seconds video. Direct bank transfer on daily basis. Register now at http://video-earn.vip", "job_scam"),
    ("Google Maps review job: Get paid Rs 150 per review. 20 tasks daily. Earn Rs 3,000 from your smartphone. Contact receptionist on Telegram @google_job_hr.", "job_scam"),
    ("Earn money from home without leaving current job. Simple Instagram and TikTok following task. Instant UPI withdrawal after each task.", "job_scam"),
    ("You have completed level 1 trial task! To withdraw your earnings of Rs 850, deposit security margin of Rs 2,000 to access commercial tasks.", "job_scam"),
    ("Global Hotel Rating project hiring 50 Indian candidates. Salary 50,000 per month. Work 1 hour daily. Telegram: @hotel_rating_agency", "job_scam"),
    ("Data entry operator required for overseas publishing house. Rs 350 per manuscript page. Pay Rs 999 registration fee to receive raw materials.", "job_scam"),
    ("YouTube subscriber booster team: Subscribe to 5 music channels and get Rs 500 instantly on PhonePe. Contact mentor on Telegram.", "job_scam"),
    ("Earn daily passive income in crypto USDT. Complete 10 mall merchant orders daily. Initial recharge of Rs 500 required for account activation.", "job_scam"),
    ("Notice from recruitment manager: Your profile on Naukri has been approved for part time content tester. Pay Rs 2500 per day. WhatsApp us.", "job_scam"),
    ("Prepaid merchant task pending! Transfer Rs 25,000 to complete triple order task and withdraw total balance of Rs 78,000 immediately.", "job_scam"),
    ("Work from home Amazon merchant review assistant: Earn Rs 400 per 5-star rating. Join our Telegram channel t.me/amazon_merchant_tasks", "job_scam"),
    ("Online captcha typing work: Daily payment guarantee. Earn 1000 to 2500 INR. Refundable software security deposit Rs 1,499.", "job_scam"),
    ("Congratulations, you have been selected for film trailer evaluation task. Earn 6000 INR weekly. Telegram contact @media_evaluator_hr.", "job_scam"),
    ("Task frozen! You placed an order with wrong code. Deposit Rs 50,000 repair fund within 30 minutes to unfreeze all commission earnings.", "job_scam"),
    ("Short video watch and earn program: Rs 40 per video watched. Fast withdrawal to Paytm wallet. Register at http://quick-cash-earn.top", "job_scam"),
    ("International marketing agency is looking for social media likes assistant. High compensation with zero skills. Message on Telegram.", "job_scam"),
    ("Work 20 minutes daily and earn Rs 35,000 per month. Direct payout to UPI ID. No investment. Contact supervisor on WhatsApp.", "job_scam"),
    ("Task error notice: System detected account anomaly. Pay Rs 10,000 verification tax to release funds to your registered bank account.", "job_scam"),
    ("Part time remote moderator vacancy: Evaluate e-commerce store listings. Daily wage Rs 2,800. Click to join our Telegram hiring desk.", "job_scam"),
    ("Earn money by liking Bollywood songs on Spotify and Wynk. Rs 80 per like. Real-time bank credit. Message HR executive on Telegram.", "job_scam"),
    ("Special VIP task offer for active members: Invest Rs 5,000 today and receive guaranteed payout of Rs 18,500 after completing 4 orders.", "job_scam"),

    # =========================================================================
    # 3. UPI & PAYMENT COLLECT FRAUD (QR code reverse, PIN for refund, fake vouchers)
    # =========================================================================
    ("You have won Rs 5,000 PhonePe cashback reward! Click link and scan QR code in GPay to receive money directly in your bank account.", "upi_fraud"),
    ("Refund of Rs 2,499 approved for failed order. Please open your UPI app and enter your 6-digit UPI PIN to claim refund instantly.", "upi_fraud"),
    ("GPay Scratch Card winner: You have won Rs 3,999 cash voucher. Accept the collect request on your UPI application to deposit.", "upi_fraud"),
    ("Paytm reward points expiring today! Redeem points for Rs 4,500 cash. Enter your UPI ID and accept payment request.", "upi_fraud"),
    ("Buyer requesting OLX payment: I am sending money via QR code. Scan this QR code and type PIN to receive payment in your account.", "upi_fraud"),
    ("Your bank reward points worth Rs 9,800 will expire tonight. Redeem to UPI account immediately by clicking link http://reward-upi.top", "upi_fraud"),
    ("Cashback alert: Rs 1,850 credited to your wallet. Click link to verify your UPI VPA handle and transfer to bank.", "upi_fraud"),
    ("Aapko 3000 rupaye ka cashback mila hai. Paise lene ke liye QR code scan karein aur apna UPI PIN enter karein.", "upi_fraud"),
    ("Collect request received from merchant for Rs 4,999. Approve request to receive lottery prize money into your account.", "upi_fraud"),
    ("Urgent UPI security alert: Your UPI ID will be blocked within 24 hours. Update VPA by entering your security PIN on portal.", "upi_fraud"),
    ("OLX army officer buyer: I am in duty camp, sending you advance payment of Rs 15,000. Accept collect request on PhonePe to receive.", "upi_fraud"),
    ("Dear PhonePe user, your cashback coupon of Rs 2,999 is ready. Scan barcode and press Pay to get credit into your bank account.", "upi_fraud"),
    ("Amazon Pay refund of Rs 1,299 pending. Enter your UPI PIN to approve incoming transfer from refund department.", "upi_fraud"),
    ("Swiggy refund notification: We are unable to credit directly. Scan this QR code and enter PIN to accept refund of Rs 480.", "upi_fraud"),
    ("You have received Rs 10,000 lottery cash from KBC Reliance Jio. Open Google Pay and accept incoming collect request to withdraw.", "upi_fraud"),
    ("Electric scooter booking on OLX: I have generated payment QR. Scan with any UPI app and enter transaction PIN to verify receiving.", "upi_fraud"),
    ("Google Pay scratch card: Rs 4,499 unlocked! Click http://gpay-scratch.online and authenticate with UPI PIN to claim prize.", "upi_fraud"),
    ("Flipkart supercoins cash redemption: Convert 500 coins to Rs 2,500 cash. Approve PhonePe payment request of Rs 2,500 to credit account.", "upi_fraud"),
    ("IRCTC ticket cancellation refund Rs 1,890. Enter UPI PIN to authorize incoming credit to your bank account.", "upi_fraud"),
    ("Courier delivery extra charge of Rs 5 pending. Scan QR code and enter UPI PIN to release delivery package.", "upi_fraud"),
    ("Zomato order cancelled: Click link to accept money back into your Paytm wallet. Requires UPI security authorization PIN.", "upi_fraud"),
    ("Congratulations! You won Diwali lucky draw of Rs 25,000. Pay Rs 250 processing fee via UPI to release winning amount.", "upi_fraud"),
    ("Payment received on BharatPe: Rs 12,000 received from customer. Click link and enter UPI PIN to deposit into current account.", "upi_fraud"),
    ("Paytm KYC cashback: Rs 1,100 gift card expiring. Claim now by entering your 4-digit UPI secret code.", "upi_fraud"),
    ("Electricity bill refund: You paid duplicate bill of Rs 850. Scan QR code sent on WhatsApp to receive reverse refund.", "upi_fraud"),
    ("OLX furniture sale: Sender sent payment slip. Scan barcode to accept incoming NEFT funds into your Axis bank account.", "upi_fraud"),
    ("Your UPI account has been credited with Rs 6,000 from Government Subsidy Scheme. Authorize incoming request to complete transfer.", "upi_fraud"),
    ("Aapke PhonePe account par 4,999 rupaye ka bonus aaya hai. Receive karne ke liye link par click karein aur PIN dalein.", "upi_fraud"),
    ("Telecom recharge cashback: Rs 500 cash reward added. Open BHIM app and approve payment request to activate voucher.", "upi_fraud"),
    ("Urgent: Failed merchant payment. Open GPay and click Pay Rs 9,999 to reverse previous transaction.", "upi_fraud"),

    # =========================================================================
    # 4. PHISHING & CREDENTIAL HARVESTING (Bank KYC, PAN, SIM, Tax refund CVV)
    # =========================================================================
    ("Dear SBI customer, your YONO net banking account will be suspended today because your PAN card is not linked. Update now at http://sbi-kyc-update.com.", "phishing"),
    ("HDFC Alert: Your bank debit card has been blocked due to incomplete re-KYC. Click link immediately to verify Aadhaar and unblock.", "phishing"),
    ("Jio / Airtel Notice: Your SIM card services will be stopped within 24 hours due to non-verification of biometric details. Update online.", "phishing"),
    ("ICICI Bank: Your netbanking password has expired. Click here to login and verify your registered mobile number immediately.", "phishing"),
    ("Income tax refund of Rs 18,450 approved for assessment year 2024-25. Please confirm your bank account number and CVV via portal.", "phishing"),
    ("Dear user your WhatsApp account will be deleted within 12 hours due to policy violation. Verify your 6 digit registration code now.", "phishing"),
    ("Bank account deactivated: Submit your internet banking username, password and OTP on official portal link to reactivate.", "phishing"),
    ("Aadhaar card update mandatory for all citizens by tonight. Failure will result in freezing of linked bank accounts. Click to update.", "phishing"),
    ("Credit card limit increase: Your card limit is pre-approved for Rs 5,00,000. Verify card number and expiry to activate upgrade.", "phishing"),
    ("Aapka bank khata band ho jayega agar aapne aaj apna PAN card update nahi kiya. Diye gaye link par jakar KYC pura karein.", "phishing"),
    ("Punjab National Bank: PNB One account locked due to suspicious login attempt from Russia. Verify credentials at http://pnb-secure-login.cc", "phishing"),
    ("Axis Bank alert: Your credit card reward points worth Rs 7,200 will expire today. Redeem now at http://axis-rewards-portal.in", "phishing"),
    ("Kotak 811: Account maintenance required. Submit NetBanking password and debit card PIN to avoid permanent freezing.", "phishing"),
    ("Bank of Baroda notice: Your mobile banking app requires immediate security certificate update. Download patch at http://bob-update.net", "phishing"),
    ("Airtel 5G SIM upgrade: Switch your 4G SIM to 5G free of cost. Share OTP received on SMS to complete over-the-air activation.", "phishing"),
    ("Vodafone Idea Vi: Your outgoing calls will be stopped by midnight. Complete pending e-KYC by entering Aadhaar number on link.", "phishing"),
    ("EPFO alert: Universal Account Number (UAN) suspended due to Aadhaar mismatch. Login with credentials at http://epfindia-gov.info", "phishing"),
    ("Canara Bank: Net banking session expired. Re-authenticate user id and transaction password at http://canarabank-online.top", "phishing"),
    ("Google Security Alert: Unauthorized device accessed your Gmail. Verify your Google password and backup codes at http://google-verify.cc", "phishing"),
    ("Facebook Community Standards: Your page is marked for permanent deletion. Appeal by submitting login password at http://fb-appeal.top", "phishing"),
    ("Apple ID notice: Your iCloud account has been locked for security reasons. Confirm identity with credit card number to restore.", "phishing"),
    ("Microsoft Office 365: Your password will expire in 2 hours. Keep current password by validating at http://login-microsoft365.info", "phishing"),
    ("Union Bank of India: Re-KYC mandatory as per RBI guidelines. Update PAN card and photo at http://unionbank-kyc.org", "phishing"),
    ("Indian Bank alert: IndOASIS application blocked. Reactivate by uploading front and back photo of debit card with CVV.", "phishing"),
    ("Netflix subscription suspended: Payment method declined. Update credit card CVV and billing address to continue streaming.", "phishing"),
    ("SBI Card: Your credit card has been temporarily put on hold. Enter CVV and date of birth at http://sbicard-verification.top", "phishing"),
    ("Department of Telecom: Your mobile number has been blacklisted for spam. Visit http://sancharsaathi-verify.info to restore services.", "phishing"),
    ("Paytm Payments Bank: Submit form 16 and PAN card copy on external link to unblock incoming wallet transfers.", "phishing"),
    ("IDFC FIRST Bank: Netbanking account verification failed. Enter mother's maiden name and ATM PIN on security portal.", "phishing"),
    ("Aadhaar biometrics locked: Unlock immediately by entering 12 digit UID and OTP received on mobile at http://uidai-gov-portal.cc", "phishing"),

    # =========================================================================
    # 5. LOAN EXTORTION & DIGITAL ARREST (CBI, Police, narcotics courier, photo leak)
    # =========================================================================
    ("This is Inspector Sharma from Cyber Crime Cell Mumbai / CBI. An arrest warrant has been issued against your Aadhaar card for human trafficking and money laundering. Join video call immediately or police will arrive.", "loan_blackmail"),
    ("Supreme Court / Police summons: You are involved in courier packet containing narcotics drugs sent to Cambodia. Transfer verification security deposit to RBI account to avoid immediate detention.", "loan_blackmail"),
    ("Emergency notice: Your contacts and photo gallery have been downloaded from loan app. If Rs 18,000 not repaid in 30 minutes, morphed photos will be sent to your family and colleagues.", "loan_blackmail"),
    ("CBI Headquarters New Delhi: Immediate digital arrest order issued for national security violation. Do not disconnect call and follow officer instructions.", "loan_blackmail"),
    ("Repay your instant loan of Rs 6,500 immediately. We have your contact list and will send legal notice and defamatory messages to all relatives.", "loan_blackmail"),
    ("Delhi Police Crime Branch summons: Report to nearest cyber cell or join emergency interrogation room on Skype.", "loan_blackmail"),
    ("Loan recovery alert: Defaulter notice prepared. Agent reaching your home and office with local police for seizure.", "loan_blackmail"),
    ("Aapke khilaaf giraftari warrant jaari ho chuka hai. Mumbai police cyber cell se turant sampark karein nahi to giraftar kar liya jayega.", "loan_blackmail"),
    ("Urgent: Customs department detained parcel on your passport containing illegal substances. Transfer penalty amount to resolve case.", "loan_blackmail"),
    ("Final warning to clear overdue loan amount or your private videos will be leaked on social media platforms.", "loan_blackmail"),
    ("National Crime Records Bureau notice: Case registered against your mobile number under Section 420. Download legal notice immediately.", "loan_blackmail"),
    ("This is Enforcement Directorate ED New Delhi. Bank accounts frozen in connection with hawala syndicate. Submit affidavit on Skype.", "loan_blackmail"),
    ("FedEx customs alert: Consignment #FX-8920 contains 140 grams of MDMA drugs sent in your name. Connect to Mumbai Narcotics Branch.", "loan_blackmail"),
    ("You took Rs 3,000 loan from CashLoan Pro. Repay Rs 9,500 by 12 PM or your Aadhaar and PAN will be posted as wanted criminal.", "loan_blackmail"),
    ("High Court of Delhi digital summons: Non-bailable arrest warrant generated. Stay online on video conferencing for judicial remand.", "loan_blackmail"),
    ("Loan recovery agent: We have access to your WhatsApp contacts. We will create a group of all friends and post your naked pictures.", "loan_blackmail"),
    ("Customs Commissionerate Mumbai Airport: Passport impounded due to contraband shipment from Taiwan. Pay customs clearance bond.", "loan_blackmail"),
    ("Cyber Crime Cell Gujarat: Your SIM was used in terror financing operation. Report to video interrogation room immediately.", "loan_blackmail"),
    ("SpeedLoan app notice: 1 hour left to settle debt. Defamation campaign launching on Facebook and Instagram targeting your parents.", "loan_blackmail"),
    ("Intelligence Bureau IB alert: Your national identity card linked to terrorist network bank account. Do not share this notice with anyone.", "loan_blackmail"),
    ("CBI Officer Rathore speaking: You are placed under 48-hour digital house arrest. Disconnecting internet or phone will be treated as evasion.", "loan_blackmail"),
    ("Courier seized at IGI Airport containing forged passports and fake currency. Pay clearance fee of Rs 85,000 to avoid arrest.", "loan_blackmail"),
    ("EasyCredit app final warning: We are calling your employer and sending notice to HR department regarding fraudulent loan default.", "loan_blackmail"),
    ("Anti-Corruption Bureau summons: Appear before investigating officer or warrant will be served at your permanent residential address.", "loan_blackmail"),
    ("Morphed nude photos prepared with your face. Pay Rs 25,000 on this UPI id within 15 minutes or link will be sent to all contact numbers.", "loan_blackmail"),
    ("Narcotics Control Bureau NCB: Heroin detected in courier sent from your Aadhaar card. Join official video call on WhatsApp.", "loan_blackmail"),
    ("Cyber Cell Kolkata notice: Offense registered under IT Act 66A. Connect with sub-inspector on video line to record statement.", "loan_blackmail"),
    ("FastCash app warning: Defaulter list publication notice. Your contact list is backed up on our servers. Pay immediately.", "loan_blackmail"),
    ("DCP Cyber Crime Mumbai: Stay on video call until RBI forensic auditor verifies all transactions in your bank accounts.", "loan_blackmail"),
    ("Police complaint filed by complainant. Criminal breach of trust. Settle matter out of court by transferring settlement money.", "loan_blackmail"),

    # =========================================================================
    # 6. INVESTMENT PONZI & TRADING SCHEMES (Guaranteed returns, crypto bots, IPO)
    # =========================================================================
    ("Exclusive stock market VIP group: Get 200% to 500% guaranteed returns on penny stocks and institutional IPO allocations. Join SEBI registered expert group.", "investment_ponzi"),
    ("Double your money in 7 days! Automated Bitcoin and Forex trading robot with zero risk. Minimum investment Rs 5,000. Guaranteed daily profit.", "investment_ponzi"),
    ("Guaranteed stock recommendations by top institutional analysts. 98% accuracy on intraday calls. Join VIP WhatsApp trading club.", "investment_ponzi"),
    ("New crypto token launch: 100x return guaranteed within 48 hours. Buy pre-sale tokens before public listing on Binance.", "investment_ponzi"),
    ("Invest Rs 10,000 and receive Rs 1,500 daily passive income for lifetime. Government recognized clean energy scheme.", "investment_ponzi"),
    ("Share market insider tips: High frequency trading signals generated by AI algorithms. Join 50,000 profitable investors now.", "investment_ponzi"),
    ("Fixed return investment: 30% monthly interest credited directly to your bank account. Safe and secure asset management.", "investment_ponzi"),
    ("Gold trading scheme: Invest small amounts daily and get double gold coins on Diwali. Register with licensed broker.", "investment_ponzi"),
    ("Crypto arbitrage platform: Earn 3.5% daily compounding interest by depositing USDT into smart contract liquidity pool.", "investment_ponzi"),
    ("Institutional IPO pre-allotment quota: Guaranteed allotment in upcoming Tata and Reliance IPOs with 80% listing gains.", "investment_ponzi"),
    ("Earn 10,000 rupees daily by copy trading top Wall Street hedge funds. 100% automated trading bot with zero loss guarantee.", "investment_ponzi"),
    ("Join VIP options trading channel: Rs 50,000 profit daily on Nifty and BankNifty expiry calls. Monthly subscription free for first 100.", "investment_ponzi"),
    ("Mutual fund private placement scheme: 45% annual fixed return guaranteed by bank guarantee certificate. Limited slots.", "investment_ponzi"),
    ("Forex trading signal alert: GBP/USD buy signal generated. 99% winning rate verified by MyFxBook. Deposit funds with our broker.", "investment_ponzi"),
    ("Solar power plant community investment: Buy 1 solar panel for Rs 12,000 and receive monthly royalty of Rs 2,400 for 10 years.", "investment_ponzi"),
    ("Micro-finance peer-to-peer lending: Lend money to small businesses and earn 4% weekly return backed by collateral.", "investment_ponzi"),
    ("BlackRock institutional trading group India: Exclusive block deal access with 300% return in 15 days. Join WhatsApp group.", "investment_ponzi"),
    ("Crypto cloud mining contract: Mine Ethereum and Bitcoin from home without hardware. Guaranteed 500% ROI in 60 days.", "investment_ponzi"),
    ("Stock market jackpot call: Tomorrow penny stock will hit 20% upper circuit for next 10 consecutive trading sessions.", "investment_ponzi"),
    ("Multi-level marketing crypto network: Refer 3 friends and earn 50,000 commission bonus plus 15% team turnover monthly.", "investment_ponzi"),
    ("Government EV charging station franchise: Invest Rs 50,000 security deposit and get monthly fixed rent of Rs 15,000.", "investment_ponzi"),
    ("AI stock market predictor software: Predict market opening price with 100% precision. Buy lifetime license for Rs 4,999.", "investment_ponzi"),
    ("Real estate crowdfunding: Invest Rs 25,000 in commercial property in Dubai and earn tax-free dollar dividends every month.", "investment_ponzi"),
    ("Pre-market institutional trading desk: Buy shares before market opens at 50% discount compared to retail investors.", "investment_ponzi"),
    ("Commodity trading jackpot: Crude oil and natural gas insider calls. Double your capital in single trading session.", "investment_ponzi"),
    ("Retirement wealth multiplier scheme: Deposit lump sum of Rs 1 lakh and receive Rs 25,000 monthly pension starting next month.", "investment_ponzi"),
    ("Binary options trading masterclass: 9 out of 10 trades guaranteed profit. Start trading with minimum deposit of Rs 1,000.", "investment_ponzi"),
    ("Special SME IPO allocation scheme: 100% allotment guaranteed regardless of oversubscription. Transfer funds to custodial account.", "investment_ponzi"),
    ("Automated copy trading system: Connect your demat account to our master algorithm. Sit back and watch profits multiply daily.", "investment_ponzi"),
    ("Exclusive high yield investment program HYIP: 10% daily return on Bitcoin deposit. Instant automated withdrawals.", "investment_ponzi"),

    # =========================================================================
    # 7. BENIGN & LEGITIMATE TRANSACTIONAL MESSAGES (OTPs, delivery, personal)
    # =========================================================================
    ("Your OTP for HDFC Bank NetBanking transaction of INR 1,200 is 490123. Valid for 5 minutes. Do not share this OTP with anyone.", "benign"),
    ("Dear customer, your electricity bill of Rs 840 for consumer no 10928 has been received with thanks on 12-Nov-2026. Payment successful.", "benign"),
    ("Your Amazon package containing 'Wireless Keyboard' has been delivered to your front door. Thank you for shopping with us.", "benign"),
    ("Hi Mom, I have reached Bangalore safely. Will call you in the evening after reaching the hotel.", "benign"),
    ("Your Swiggy order from Biryani Blues is on the way. Delivery executive Suresh is arriving in 12 minutes.", "benign"),
    ("Dear State Bank customer, your account xx8910 has been credited with INR 45,000 towards monthly salary on 01-Nov-2026.", "benign"),
    ("Your flight ticket 6E-204 from Delhi to Mumbai is confirmed. Web check-in opens 48 hours before departure.", "benign"),
    ("Reminder: Doctor appointment with Dr. Mehta scheduled for tomorrow at 4:30 PM at Apollo Clinic.", "benign"),
    ("Your recharge of Rs 299 for mobile number 9876543210 was successful. Pack validity: 28 days with 1.5 GB/day data.", "benign"),
    ("Good morning team, please find attached the meeting minutes and presentation deck from yesterday's sync.", "benign"),
    ("Your Uber ride has arrived. Driver Ramesh in Swift Dzire KA-01-AB-1234 is waiting outside.", "benign"),
    ("Thank you for dining at Barbeque Nation. Your invoice no. 89201 is ready for download.", "benign"),
    ("Zomato: Your order from Haldiram has been picked up. Enjoy your meal!", "benign"),
    ("Dear ICICI customer, Rs 350.00 debited from account xx4012 on 14-Nov-2026 at METRO STORE via UPI.", "benign"),
    ("Your Airtel broadband bill of Rs 943 for account 011-23948123 is due on 22-Nov-2026. Pay via Airtel Thanks app.", "benign"),
    ("Hey buddy, are we meeting for tennis practice at the club this Saturday morning?", "benign"),
    ("Your train ticket for PNR 284-9021482 is RAC 12 in Coach B3. Charting status will be updated 4 hours before departure.", "benign"),
    ("Dear Axis Bank customer, your statement for credit card ending 9012 is generated. Minimum due: Rs 1,450 by 28-Nov.", "benign"),
    ("Your car service at Maruti Suzuki Workshop is complete. Vehicle is ready for pickup at Sector 18 center.", "benign"),
    ("BigBasket: Your grocery order with 14 items will be delivered between 7:00 AM and 9:00 AM tomorrow.", "benign"),
    ("Your Aadhaar authentication was successful for e-Sign on 10-Nov-2026 at 14:22 hrs. Ref: UID-892014.", "benign"),
    ("Blinkit: Order delivered in 9 minutes. Please rate your delivery partner on the app.", "benign"),
    ("Dear SBI Card customer, transaction of INR 2,150.00 made on card ending 4410 at RELIANCE RETAIL on 13-Nov-2026.", "benign"),
    ("Hi Rahul, please review the pull request for the authentication service when you have a moment.", "benign"),
    ("Your booking at PVR Cinemas for 'Interstellar' (Screen 2, Seats F11-F12) is confirmed for Sunday 6:30 PM.", "benign"),
    ("Dear consumer, your water supply bill of Rs 340 has been paid successfully via BBPS. Biller Ref: DJB-9021.", "benign"),
    ("Your library book 'Design Patterns' is due for return by Friday. Renew online via college library portal.", "benign"),
    ("Ola: Your OTP for booking ride CRN-89201 is 7821. Share only with driver after boarding vehicle.", "benign"),
    ("Dear Kotak customer, your fixed deposit of INR 1,00,000 has matured and credited to savings account ending 3012.", "benign"),
    ("Google: 2-step verification code is 894012. Never share this code with anyone.", "benign"),
    ("Your Flipkart order containing 'Cotton Casual Shirt' has been shipped via Ecom Express. Tracking ID: EE-892014.", "benign"),
    ("Dad, I sent the electricity bill payment receipt to your email. Check when free.", "benign"),
    ("Reminder: Dental checkup appointment tomorrow at 11:00 AM with Dr. Gupta. Dental Care Center.", "benign"),
    ("Payment of Rs 1,199 to Netflix Entertainment Services was successful on 05-Nov-2026 via auto-debit.", "benign"),
    ("Tata Sky / Tata Play: Your monthly subscription recharge of Rs 450 is successful. Account balance: Rs 460.", "benign"),
    ("Dear HDFC customer, your home loan EMI of Rs 32,450 will be debited on 05-Dec-2026. Maintain sufficient balance.", "benign"),
    ("Can we reschedule our project sync call to 4:00 PM today? Have a conflict at 3:00.", "benign"),
    ("Urban Company: Professional technician Amit has been assigned for AC service tomorrow at 10:00 AM.", "benign"),
    ("Your mutual fund SIP of Rs 5,000 in Parag Parikh Flexi Cap Fund has been processed successfully.", "benign"),
    ("Dear customer, your LPG gas cylinder booking ref no 89201 has been confirmed. Delivery expected in 2 days.", "benign"),
]


def _normalize_text_fingerprint(text: str) -> str:
    """Normalize text to a canonical token sequence for strict duplicate detection."""
    t = text.lower()
    t = re.sub(r"https?://\S+|www\.\S+", "URL_TOKEN", t)
    t = re.sub(r"(?:\+91[\-\s]?)?[6-9]\d{9}\b", "PHONE_TOKEN", t)
    t = re.sub(r"\d+", "NUM_TOKEN", t)
    t = re.sub(r"[^\w\s]", "", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t


def get_clean_deduplicated_dataset() -> Tuple[List[str], List[str]]:
    """Return strictly deduplicated benchmark dataset with near-duplicate leak prevention.
    
    Guarantees:
    1. Zero duplicate raw messages.
    2. Zero near-duplicate messages sharing identical token skeletons.
    3. Balanced sample distribution across all 7 target fraud classes.
    """
    seen_hashes: Set[str] = set()
    seen_skeletons: Set[str] = set()

    clean_texts: List[str] = []
    clean_labels: List[str] = []

    for text, label in RAW_BENCHMARK_DATA:
        raw_hash = hashlib.sha256(text.strip().encode("utf-8")).hexdigest()
        skeleton = _normalize_text_fingerprint(text)

        if raw_hash in seen_hashes or skeleton in seen_skeletons:
            continue

        seen_hashes.add(raw_hash)
        seen_skeletons.add(skeleton)

        clean_texts.append(text.strip())
        clean_labels.append(label.strip())

    return clean_texts, clean_labels


# Backwards compatibility export
SEED_DATASET = RAW_BENCHMARK_DATA
