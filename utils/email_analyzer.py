from ml.prediction import predict_message

from utils.company_verifier import verify_company
from utils.url_checker import check_urls


def analyze_message(message):

    prediction = predict_message(message)

    prediction = prediction.lower()

    risk_score = 0

    reasons = []

    # -----------------------------------
    # AI MODEL ANALYSIS
    # -----------------------------------
    if prediction == "scam":

        risk_score += 70

        reasons.append(
            "AI model detected scam-like patterns"
        )

    else:

        risk_score += 15

        reasons.append(
            "Message appears relatively safe"
        )

    # -----------------------------------
    # COMPANY VERIFICATION
    # -----------------------------------
    suspicious_company, company_reasons = verify_company(message)

    if suspicious_company:

        risk_score += 25

        reasons.extend(company_reasons)

    # -----------------------------------
    # URL PHISHING DETECTION
    # -----------------------------------
    suspicious_url, url_reasons = check_urls(message)

    if suspicious_url:

        risk_score += 75

        reasons.append(
            "High-risk phishing URL detected"
        )

        reasons.extend(url_reasons)

    # -----------------------------------
    # EXTRA SCAM KEYWORDS
    # -----------------------------------
    risky_keywords = [

        "registration fee",
        "pay now",
        "telegram",
        "urgent",
        "limited slots",
        "processing fee",
        "click here",
        "apply now"

    ]

    for keyword in risky_keywords:

        if keyword.lower() in message.lower():

            risk_score += 10

            reasons.append(
                f"Suspicious keyword detected: {keyword}"
            )

    # -----------------------------------
    # LIMIT SCORE
    # -----------------------------------
    if risk_score > 100:

        risk_score = 100

    # -----------------------------------
    # FINAL CLASSIFICATION
    # -----------------------------------
    if risk_score >= 70:

        result = "SCAM ALERT ⚠️"

        threat_level = "HIGH RISK"

    elif risk_score >= 50:

        result = "SUSPICIOUS ⚠️"

        threat_level = "MEDIUM RISK"

    else:

        result = "LIKELY SAFE ✅"

        threat_level = "LOW RISK"

    return {

        "result": result,

        "risk_score": risk_score,

        "threat_level": threat_level,

        "reasons": reasons
    }