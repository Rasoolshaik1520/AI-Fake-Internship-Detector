import re


def check_urls(message):

    suspicious = False

    reasons = []

    # Extract URLs from message
    urls = re.findall(
        r'https?://\S+|www\.\S+',
        message.lower()
    )

    # Suspicious patterns
    suspicious_keywords = [

        ".xyz",
        ".tk",
        ".ml",
        ".ga",

        "bit.ly",
        "tinyurl",

        "telegram",
        "whatsapp",

        "free",
        "bonus",

        "amaz0n",
        "g00gle",
        "micr0soft"
    ]

    # Analyze URLs
    for url in urls:

        for keyword in suspicious_keywords:

            if keyword in url:

                suspicious = True

                reasons.append(
                    f"Suspicious URL detected: {url}"
                )

    return suspicious, reasons