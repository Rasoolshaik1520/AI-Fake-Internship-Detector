import re


def verify_company(message):

    suspicious = False

    reasons = []

    # Famous company domains
    official_domains = {
        "google": "google.com",
        "amazon": "amazon.com",
        "microsoft": "microsoft.com",
        "infosys": "infosys.com",
        "tcs": "tcs.com",
        "wipro": "wipro.com"
    }

    # Extract emails
    emails = re.findall(
        r'[\w\.-]+@[\w\.-]+',
        message.lower()
    )

    for email in emails:

        domain = email.split('@')[-1]

        for company, official_domain in official_domains.items():

            # Company name present
            if company in email:

                # Fake domain detection
                if official_domain not in domain:

                    suspicious = True

                    reasons.append(
                        f"Possible fake {company} HR email detected: {email}"
                    )

    return suspicious, reasons