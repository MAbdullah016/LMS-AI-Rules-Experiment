from rest_framework_simplejwt.tokens import RefreshToken


def issue_applicant_token_pair(applicant_id: int) -> dict:
    refresh = RefreshToken()
    refresh["applicant_id"] = applicant_id
    refresh["role"] = "APPLICANT"

    access = refresh.access_token
    return {
        "access": str(access),
        "refresh": str(refresh),
        "expires_in": int(access.lifetime.total_seconds()),
    }