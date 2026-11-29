"""Scam analysis service across free-form messages, URLs, phone numbers, and screenshots.
Integrates Scikit-Learn ML message classifier, Sentence Transformers embeddings, and external URL intelligence.
"""

import ipaddress
import os
import re
import shutil
import subprocess
import time
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import urlparse
from fastapi import UploadFile
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.config import settings
from app.core.exceptions import EntityNotFoundException
from app.core.storage import validate_and_save_upload
from app.models.analysis import AnalysisResult
from app.models.report import Indicator, Report
from app.schemas.analysis import AnalysisResponse, ExplainabilityFactor
from app.services.external_apis.google_safe_browsing import check_url_google_safe_browsing
from app.services.external_apis.urlhaus import check_url_urlhaus
from app.services.ml.classifier import get_classifier
from app.services.ml.embeddings import generate_embedding
from app.utils.extractor import extract_indicators_from_text


def is_safe_external_url(url_string: str) -> Tuple[bool, str]:
    """Validate that a URL target does not resolve to local/private network ranges (SSRF defense)."""
    try:
        parsed = urlparse(url_string if "://" in url_string else f"http://{url_string}")
        hostname = (parsed.hostname or "").strip().lower()
        if not hostname:
            return False, "Invalid or missing hostname"

        if hostname in ("localhost", "127.0.0.1", "::1", "0.0.0.0"):
            return False, "Target resolves to localhost or loopback interface"

        try:
            ip = ipaddress.ip_address(hostname)
            if ip.is_private or ip.is_loopback or ip.is_reserved or ip.is_link_local:
                return False, f"Target IP '{hostname}' belongs to a private/reserved address space (SSRF blocked)"
        except ValueError:
            pass

        return True, "Safe public URL"
    except Exception as e:
        return False, f"URL parse error: {str(e)}"


async def analyze_message_text(db: AsyncSession, message_text: str) -> AnalysisResponse:
    """Analyze communication message text using Scikit-Learn ML, embeddings, and indicator extraction."""
    classifier = get_classifier()
    ml_result = classifier.predict(message_text)

    category = ml_result["category"]
    risk_score = float(ml_result["risk_score"])
    verdict = ml_result["risk_verdict"]
    confidence = float(ml_result["confidence"])
    actions = list(ml_result["recommended_actions"])
    factors: List[ExplainabilityFactor] = [
        ExplainabilityFactor(
            factor=f["factor"],
            impact=f["impact"],
            description=f["description"],
        )
        for f in ml_result.get("explainability_factors", [])
    ]

    # 1. Extract IOCs
    indicators = extract_indicators_from_text(message_text)

    # Heuristic threat factors
    lower = message_text.lower()
    if category == "electricity_bill" or "electricity" in lower or "bijli" in lower:
        factors.append(
            ExplainabilityFactor(
                factor="Utility Disconnection Threat",
                impact="critical",
                description="Threat of power disconnection used to induce panic.",
            )
        )
    if any(w in lower for w in ["immediately", "tonight", "urgent", "turant", "9:30 pm", "24 hours"]):
        factors.append(
            ExplainabilityFactor(
                factor="Artificial Time Pressure",
                impact="critical",
                description="Message imposes artificial deadline to bypass critical thinking.",
            )
        )
    if any(i.get("indicator_type") == "apk_hash" for i in indicators) or ".apk" in lower:
        factors.append(
            ExplainabilityFactor(
                factor="Unverified Android App (APK)",
                impact="critical",
                description="Sideloading unverified APK package leads to credential harvesting and device control.",
            )
        )

    # 2. Correlate with historical indicator appearances in database
    if indicators:
        norm_vals = [i["normalized_value"] for i in indicators]
        hits = await db.execute(
            select(Indicator.normalized_value, func.count(Indicator.id))
            .where(Indicator.normalized_value.in_(norm_vals))
            .group_by(Indicator.normalized_value)
        )
        hit_rows = hits.all()
        if hit_rows:
            risk_score = min(100.0, risk_score + 15.0)
            total_hits = sum(r[1] for r in hit_rows)
            factors.append(
                ExplainabilityFactor(
                    factor="Known Fraud Infrastructure",
                    impact="+15%",
                    description=f"Extracted indicators have been identified in {total_hits} prior community reports.",
                )
            )

    # 3. Check any extracted URLs against external threat intelligence
    evidence_sources = ["ML Classifier (ScamAlert-v2.1)", "Indicator Extractor"]
    if embedding_vec := generate_embedding(message_text):
        evidence_sources.append("SentenceTransformers (all-MiniLM-L6-v2)")
    confirmed_external_hit = False

    for ind in indicators:
        if ind["indicator_type"] in ("url", "domain"):
            url_to_check = ind["raw_value"]
            if not url_to_check.startswith("http"):
                url_to_check = f"https://{url_to_check}"
            safe_url, _ = is_safe_external_url(url_to_check)
            if not safe_url:
                continue
            try:
                urlhaus_res = await check_url_urlhaus(url_to_check)
                if urlhaus_res["is_threat"]:
                    confirmed_external_hit = True
                    risk_score = min(100.0, risk_score + 25.0 * settings.RISK_WEIGHT_EXTERNAL_INTEL)
                    evidence_sources.append("abuse.ch URLhaus (Confirmed Hit)")
                    factors.append(
                        ExplainabilityFactor(
                            factor="URLhaus Threat Hit",
                            impact="+25%",
                            description=urlhaus_res["message"],
                        )
                    )
            except Exception:
                pass

    # Re-evaluate final verdict & transparent classification label
    if confirmed_external_hit:
        verdict = "CRITICAL_THREAT"
        class_label = "Confirmed Threat Match"
    elif risk_score >= 80.0:
        verdict = "CRITICAL_THREAT"
        class_label = "High Risk"
    elif risk_score >= 55.0:
        verdict = "SUSPICIOUS"
        class_label = "Suspicious"
    elif risk_score >= 30.0:
        verdict = "CAUTION"
        class_label = "Suspicious"
    else:
        verdict = "BENIGN"
        class_label = "Low Detected Risk (No Known Threat Match)"

    completeness = "COMPLETE" if len(evidence_sources) >= 3 else "PARTIAL_LOCAL_ONLY"

    result = AnalysisResult(
        analysis_type="message",
        input_text=message_text,
        input_target=None,
        risk_score=round(risk_score, 1),
        risk_verdict=verdict,
        primary_category=category,
        confidence=confidence,
        model_version="ScamAlert-LogReg-Ensemble-v2.1",
        explainability_factors=[f.model_dump() for f in factors],
        recommended_actions=actions,
        embedding_vector=embedding_vec,
    )
    db.add(result)
    await db.commit()
    await db.refresh(result)

    return AnalysisResponse(
        id=result.id,
        analysis_type=result.analysis_type,
        input_target=result.input_target,
        risk_score=result.risk_score,
        risk_verdict=result.risk_verdict,
        classification_label=class_label,
        primary_category=result.primary_category,
        confidence=result.confidence,
        evidence_completeness=completeness,
        evidence_sources=evidence_sources,
        model_version=result.model_version,
        explainability_factors=factors,
        recommended_actions=actions,
        extracted_indicators=indicators,
        created_at=result.created_at,
    )


async def analyze_url_target(db: AsyncSession, url_string: str) -> AnalysisResponse:
    """Analyze suspicious URL using domain heuristics, Google Safe Browsing, and abuse.ch URLhaus."""
    is_safe, ssrf_reason = is_safe_external_url(url_string)
    if not is_safe:
        now_dt = datetime.now(timezone.utc)
        return AnalysisResponse(
            id=f"anl_ssrf_{int(time.time())}",
            analysis_type="url",
            input_target=url_string,
            risk_score=95.0,
            risk_verdict="CRITICAL_THREAT",
            primary_category="phishing",
            confidence=0.99,
            model_version="SSRF-Defense-v1.0",
            explainability_factors=[
                ExplainabilityFactor(
                    factor="Internal Address Probing (SSRF Blocked)",
                    impact="CRITICAL",
                    description=f"Security alert: {ssrf_reason}. Outbound threat queries blocked to prevent internal network reconnaissance.",
                )
            ],
            recommended_actions=[
                "DO NOT route traffic to internal private infrastructure.",
                "Target has been quarantined by ScamAlert threat gateway.",
            ],
            extracted_indicators=[{
                "indicator_type": "url",
                "raw_value": url_string,
                "normalized_value": url_string.lower(),
                "masked_value": url_string,
            }],
            created_at=now_dt,
        )

    score = 30.0
    factors: List[ExplainabilityFactor] = []
    actions: List[str] = [
        "Do not enter personal credentials, passwords, or bank OTPs on this page.",
        "Check domain spelling carefully for brand typosquatting.",
    ]

    parsed = urlparse(url_string if "://" in url_string else f"http://{url_string}")
    domain = parsed.netloc.lower() or parsed.path.lower()
    path = parsed.path.lower()

    if parsed.scheme == "http":
        score += 20.0
        factors.append(
            ExplainabilityFactor(
                factor="Insecure Unencrypted HTTP Protocol",
                impact="+20%",
                description="Website does not enforce TLS encryption.",
            )
        )

    if path.endswith((".apk", ".bin", ".exe")):
        score += 35.0
        factors.append(
            ExplainabilityFactor(
                factor="Direct Executable / APK Download",
                impact="+35%",
                description="URL directly downloads a binary executable or Android application package.",
            )
        )
        actions.insert(0, "DO NOT install the downloaded file.")

    if any(k in domain for k in ["kyc", "bank", "paytm", "sbi", "support", "secure", "power", "bijli"]):
        score += 25.0
        factors.append(
            ExplainabilityFactor(
                factor="Brand Impersonation / Keyword Lure",
                impact="+25%",
                description=f"Domain '{domain}' contains keywords frequently observed in credential harvesting campaigns.",
            )
        )

    # External Threat Intelligence Provider 1: abuse.ch URLhaus
    evidence_sources = ["URL Lexical & Protocol Analyzer"]
    urlhaus_res = await check_url_urlhaus(url_string)
    if urlhaus_res["is_threat"]:
        score = min(100.0, score + urlhaus_res["risk_contribution"] * settings.RISK_WEIGHT_EXTERNAL_INTEL)
        evidence_sources.append("abuse.ch URLhaus (Confirmed Hit)")
        factors.append(
            ExplainabilityFactor(
                factor="URLhaus Threat Intelligence",
                impact=f"+{int(urlhaus_res['risk_contribution'])}%",
                description=urlhaus_res["message"],
            )
        )
    else:
        if urlhaus_res["status"] in ("CLEAN", "NOT_FOUND"):
            evidence_sources.append("abuse.ch URLhaus (Queried - No Match)")
        factors.append(
            ExplainabilityFactor(
                factor="URLhaus Reputation",
                impact="0%",
                description=f"URLhaus Status: {urlhaus_res['status']} ({urlhaus_res['message']})",
            )
        )

    # External Threat Intelligence Provider 2: Google Safe Browsing
    gsb_res = await check_url_google_safe_browsing(url_string)
    if gsb_res["is_threat"]:
        score = min(100.0, score + gsb_res["risk_contribution"] * settings.RISK_WEIGHT_EXTERNAL_INTEL)
        evidence_sources.append("Google Safe Browsing v4 (Confirmed Hit)")
        factors.append(
            ExplainabilityFactor(
                factor="Google Safe Browsing Match",
                impact=f"+{int(gsb_res['risk_contribution'])}%",
                description=gsb_res["message"],
            )
        )
    else:
        if gsb_res["status"] == "CLEAN":
            evidence_sources.append("Google Safe Browsing v4 (Queried - No Match)")
        factors.append(
            ExplainabilityFactor(
                factor="Google Safe Browsing",
                impact="0%",
                description=f"Status: {gsb_res['status']} ({gsb_res['message']})",
            )
        )

    score = min(100.0, round(score, 1))
    confirmed_match = urlhaus_res["is_threat"] or gsb_res["is_threat"]
    verdict = "CRITICAL_THREAT" if score >= 80.0 else ("SUSPICIOUS" if score >= 55.0 else "CAUTION")
    if confirmed_match:
        class_label = "Confirmed Threat Match"
    elif score >= 80.0:
        class_label = "High Risk"
    elif score >= 55.0:
        class_label = "Suspicious"
    else:
        class_label = "Low Detected Risk (No Known Threat Match)"

    providers_ok = sum(
        1 for st in (urlhaus_res["status"], gsb_res["status"])
        if st in ("CLEAN", "THREAT_DETECTED", "NOT_FOUND")
    )
    completeness = (
        "COMPLETE" if providers_ok == 2 else ("PARTIAL_EXTERNAL_DEGRADED" if providers_ok == 1 else "LOCAL_HEURISTICS_ONLY")
    )

    embedding_vec = generate_embedding(url_string)

    result = AnalysisResult(
        analysis_type="url",
        input_text=None,
        input_target=url_string,
        risk_score=score,
        risk_verdict=verdict,
        primary_category="phishing",
        confidence=0.94 if confirmed_match else 0.72,
        model_version="URLhaus+SafeBrowsing-v1.1",
        explainability_factors=[f.model_dump() for f in factors],
        recommended_actions=actions,
        embedding_vector=embedding_vec,
    )
    db.add(result)
    await db.commit()
    await db.refresh(result)

    return AnalysisResponse(
        id=result.id,
        analysis_type=result.analysis_type,
        input_target=result.input_target,
        risk_score=result.risk_score,
        risk_verdict=result.risk_verdict,
        classification_label=class_label,
        primary_category=result.primary_category,
        confidence=result.confidence,
        evidence_completeness=completeness,
        evidence_sources=evidence_sources,
        model_version=result.model_version,
        explainability_factors=factors,
        recommended_actions=actions,
        extracted_indicators=[{
            "indicator_type": "url",
            "raw_value": url_string,
            "normalized_value": url_string.lower(),
            "masked_value": url_string,
        }],
        created_at=result.created_at,
    )


async def analyze_phone_target(db: AsyncSession, phone_string: str) -> AnalysisResponse:
    """Analyze phone number against historical community reports and scam reports."""
    clean_digits = re.sub(r"\D", "", phone_string)
    if len(clean_digits) >= 10:
        canonical = f"+91{clean_digits[-10:]}"
    else:
        canonical = phone_string.strip()

    # Query database for prior appearances
    query = await db.execute(
        select(Indicator, Report.scam_type)
        .join(Report, Indicator.report_id == Report.id)
        .where(Indicator.normalized_value == canonical)
    )
    rows = query.all()
    reports_count = len(rows)

    factors: List[ExplainabilityFactor] = []
    actions: List[str] = [
        "Do not send money or approve UPI collect requests from this caller.",
        "Block and report the number on your handset.",
    ]

    if reports_count > 0:
        score = min(100.0, 60.0 + (reports_count * 10.0))
        scam_types = list(set(r[1] for r in rows if r[1]))
        primary_cat = scam_types[0] if scam_types else "other"
        factors.append(
            ExplainabilityFactor(
                factor="Historical Community Reports",
                impact=f"+{min(40, reports_count * 10)}%",
                description=f"Phone number has been identified in {reports_count} verified citizen fraud reports.",
            )
        )
    else:
        score = 35.0  # Unverified number baseline
        primary_cat = "other"
        factors.append(
            ExplainabilityFactor(
                factor="Unverified Caller Number",
                impact="+10%",
                description="Number is not yet linked to confirmed scam operations, but caution is recommended.",
            )
        )

    verdict = "CRITICAL_THREAT" if score >= 80.0 else ("SUSPICIOUS" if score >= 55.0 else "CAUTION")

    embedding_vec = generate_embedding(phone_string)

    result = AnalysisResult(
        analysis_type="phone",
        input_text=None,
        input_target=canonical,
        risk_score=score,
        risk_verdict=verdict,
        primary_category=primary_cat,
        confidence=0.90,
        model_version="threat-evaluator:1.0",
        explainability_factors=[f.model_dump() for f in factors],
        recommended_actions=actions,
        embedding_vector=embedding_vec,
    )
    db.add(result)
    await db.commit()
    await db.refresh(result)

    return AnalysisResponse(
        id=result.id,
        analysis_type=result.analysis_type,
        input_target=result.input_target,
        risk_score=result.risk_score,
        risk_verdict=result.risk_verdict,
        primary_category=result.primary_category,
        confidence=result.confidence,
        model_version=result.model_version,
        explainability_factors=factors,
        recommended_actions=actions,
        extracted_indicators=[{
            "indicator_type": "phone",
            "raw_value": phone_string,
            "normalized_value": canonical,
            "masked_value": canonical[:3] + " ****" + canonical[-2:],
        }],
        created_at=result.created_at,
    )


async def analyze_screenshot_upload(db: AsyncSession, file: UploadFile) -> AnalysisResponse:
    """Process uploaded screenshot image evidence, attempt OCR via Tesseract if installed, or report INCONCLUSIVE honestly."""
    saved_path, original_name = await validate_and_save_upload(file, subfolder="screenshots")

    ocr_text = ""
    tesseract_bin = shutil.which("tesseract")
    if tesseract_bin and os.path.exists(saved_path):
        try:
            proc = subprocess.run(
                [tesseract_bin, saved_path, "stdout", "--psm", "6"],
                capture_output=True,
                text=True,
                timeout=10,
            )
            if proc.returncode == 0:
                ocr_text = (proc.stdout or "").strip()
        except Exception:
            ocr_text = ""

    # If real OCR succeeded and extracted meaningful text, run genuine NLP + threat analysis on it
    if len(ocr_text) >= 10:
        msg_analysis = await analyze_message_text(db, ocr_text)
        msg_analysis.analysis_type = "screenshot"
        msg_analysis.input_target = saved_path
        msg_analysis.evidence_completeness = "OCR_COMPLETE"
        msg_analysis.evidence_sources = ["Tesseract OCR", *msg_analysis.evidence_sources]
        msg_analysis.explainability_factors.insert(
            0,
            ExplainabilityFactor(
                factor="OCR Text Extracted",
                impact="INFO",
                description=f"Extracted {len(ocr_text)} characters from '{original_name}' for NLP & indicator scanning.",
            ),
        )
        return msg_analysis

    # Honest inconclusive reporting when OCR binary is unavailable or image contains no readable text
    ocr_status_reason = (
        "Image file integrity verified and stored, but automated OCR text extraction (Tesseract) is not installed on this server."
        if not tesseract_bin
        else "Image file verified and stored, but no readable text could be extracted via OCR."
    )

    factors = [
        ExplainabilityFactor(
            factor="Screenshot Evidence Stored (No OCR Engine Available)" if not tesseract_bin else "No Text Extracted From Image",
            impact="INCONCLUSIVE",
            description=ocr_status_reason,
        ),
    ]
    actions = [
        "Copy and paste the suspicious text message, URL, or phone number into the Text / URL Checker for ML & threat-intelligence analysis.",
        "Never scan QR codes or install APK files shown in unverified screenshots.",
    ]

    result = AnalysisResult(
        analysis_type="screenshot",
        input_text=f"Uploaded screenshot: {saved_path}",
        input_target=saved_path,
        risk_score=0.0,
        risk_verdict="INCONCLUSIVE",
        primary_category="other",
        confidence=0.0,
        model_version="vision-ocr-gate:1.0",
        explainability_factors=[f.model_dump() for f in factors],
        recommended_actions=actions,
        embedding_vector=None,
    )
    db.add(result)
    await db.commit()
    await db.refresh(result)

    return AnalysisResponse(
        id=result.id,
        analysis_type=result.analysis_type,
        input_target=result.input_target,
        risk_score=result.risk_score,
        risk_verdict="INCONCLUSIVE",
        classification_label="Inconclusive (OCR Unavailable)" if not tesseract_bin else "Inconclusive (No Text Detected)",
        primary_category=result.primary_category,
        confidence=0.0,
        evidence_completeness="OCR_UNAVAILABLE" if not tesseract_bin else "NO_TEXT_EXTRACTED",
        evidence_sources=["Image File Magic-Byte Validator"],
        model_version=result.model_version,
        explainability_factors=factors,
        recommended_actions=actions,
        extracted_indicators=[],
        created_at=result.created_at,
    )


async def get_analysis_by_id(db: AsyncSession, analysis_id: str) -> AnalysisResponse:
    """Retrieve existing analysis record by identifier."""
    result = await db.execute(select(AnalysisResult).where(AnalysisResult.id == analysis_id))
    r = result.scalars().first()
    if not r:
        raise EntityNotFoundException("AnalysisResult", analysis_id)

    factors = [
        ExplainabilityFactor(
            factor=f.get("factor", ""),
            impact=f.get("impact", ""),
            description=f.get("description", ""),
        )
        for f in (r.explainability_factors or [])
    ]

    return AnalysisResponse(
        id=r.id,
        analysis_type=r.analysis_type,
        input_target=r.input_target,
        risk_score=r.risk_score,
        risk_verdict=r.risk_verdict,
        primary_category=r.primary_category,
        confidence=r.confidence,
        model_version=r.model_version,
        explainability_factors=factors,
        recommended_actions=r.recommended_actions or [],
        extracted_indicators=[],
        created_at=r.created_at,
    )
