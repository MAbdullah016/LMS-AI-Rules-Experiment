
import hashlib
import secrets

from datetime import timedelta

from django.db import transaction
from django.utils import timezone

from user_authentication.models.user_authentication import UserAuthentication
from users.models.user import User as UserModel


class UserAuthenticationOperations:

    # ------------------------------------------
    # Password Setup / Reset Token Operations
    # ------------------------------------------

    @staticmethod
    def generate_password_setup_token(user_id: int, token_purpose: str) -> str:
        token = secrets.token_urlsafe(32)
        token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()

        UserAuthentication.objects.create(
            user_id=user_id,
            token_hash=token_hash,
            token_purpose=token_purpose,
            expires_at=timezone.now() + timedelta(minutes=15)
        )

        return token

    @staticmethod
    def get_valid_user_id(token: str, token_purpose: str):
        token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()

        authentication = UserAuthentication.objects.filter(
            token_hash=token_hash,
            token_purpose=token_purpose,
            used_at__isnull=True,
            expires_at__gt=timezone.now()
        ).first()

        if authentication is None:
            return None

        return authentication.user_id

    @staticmethod
    def mark_token_as_used(token: str, token_purpose: str) -> None:
        token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()

        UserAuthentication.objects.filter(
            token_hash=token_hash,
            token_purpose=token_purpose,
            used_at__isnull=True,
            expires_at__gt=timezone.now()
        ).update(used_at=timezone.now())

    # ------------------------------------------
    # Password Authentication Operations
    # ------------------------------------------

    @staticmethod
    def check_password(identifier: str, password: str, user_id: int | None = None):

        if user_id is not None:
            user = UserModel.objects.filter(pk=user_id).first()

        elif "@" in identifier:
            user = UserModel.objects.filter(email=identifier.lower()).first()

        else:
            user = None

        if user is None or not user.check_password(password):
            return None

        return user

    @staticmethod
    def has_password(user_id: int) -> bool:
        user = UserModel.objects.get(id=user_id)
        return user.has_usable_password()

    @staticmethod
    def set_password(user_id: int, password: str):
        user = UserModel.objects.get(id=user_id)
        user.set_password(password)
        user.save(update_fields=["password"])
        return user

    @staticmethod
    def reset_password(token: str, token_purpose: str, password: str):

        token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()

        with transaction.atomic():

            authentication = UserAuthentication.objects.select_for_update().filter(
                token_hash=token_hash,
                token_purpose=token_purpose,
                used_at__isnull=True,
                expires_at__gt=timezone.now()
            ).first()

            if authentication is None:
                return None

            user = UserModel.objects.select_for_update().get(
                id=authentication.user_id
            )

            user.set_password(password)
            user.save(update_fields=["password"])

            authentication.used_at = timezone.now()
            authentication.save(update_fields=["used_at"])

            return user

    @staticmethod
    def touch_last_login(user_id: int) -> None:
        UserModel.objects.filter(id=user_id).update(
            last_login=timezone.now()
        )

    # ------------------------------------------
    # JWT Blacklist Operations
    # ------------------------------------------

    @staticmethod
    def is_token_blacklisted(jti: str) -> bool:

        return UserAuthentication.objects.filter(
            jti=jti,
            is_blacklisted=True,
            expires_at__gt=timezone.now()
        ).exists()

    @staticmethod
    def blacklist_token(
        user_id: int,
        jti: str,
        expires_at
    ) -> None:

        UserAuthentication.objects.update_or_create(
            jti=jti,
            defaults={
                "user_id": user_id,
                "is_blacklisted": True,
                "expires_at": expires_at
            }
        )
