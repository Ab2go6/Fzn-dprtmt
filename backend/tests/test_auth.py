import pytest
from fastapi import HTTPException

from app.api.v1.auth import forgot_password
from app.schemas.auth import PasswordResetRequest


@pytest.mark.asyncio
async def test_forgot_password_reports_unconfigured_email_delivery():
    request = PasswordResetRequest(email="person@example.com")

    with pytest.raises(HTTPException) as error:
        await forgot_password(request)

    assert error.value.status_code == 503
    assert "email delivery is not configured" in error.value.detail
