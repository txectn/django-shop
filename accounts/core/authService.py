from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction

from accounts.core.exceptions import IdentityConflictError
from accounts.core.jwtService import JwtService
from accounts.core.profileService import ProfileService
from accounts.core.resolver import AuthResolver

class AuthService:
    @classmethod
    def authenticate(cls, provider: str, token: str):
        provider = AuthResolver.resolve(provider)
        identity = provider.validate_token(token)

        User = get_user_model()
        manager = User._default_manager

        with transaction.atomic():
            user = None
            created = False

            # 1. Find user by verified email.
            if identity.email_verified and identity.email:
                user = (
                    manager.select_for_update()
                    .filter(email=identity.email)
                    .first()
                )

            # 2. Fall back to provider UID.
            if user is None:
                user = (
                    manager.select_for_update()
                    .filter(provider_uid=identity.provider_uid)
                    .first()
                )

            # 3. Create user if neither identifier matches.
            if user is None:
                try:
                    with transaction.atomic():
                        user = manager.create_user(
                            email=(
                                identity.email
                                if identity.email_verified
                                else None
                            ),
                            provider_uid=identity.provider_uid,
                            is_verified=identity.email_verified,
                            first_name=identity.first_name,
                            last_name=identity.last_name,
                        )

                    created = True

                except IntegrityError as exc:
                    # Handle concurrent user creation.

                    if identity.email_verified and identity.email:
                        user = (
                            manager.select_for_update()
                            .filter(email=identity.email)
                            .first()
                        )

                    if user is None:
                        user = (
                            manager.select_for_update()
                            .filter(provider_uid=identity.provider_uid)
                            .first()
                        )

                    if user is None:
                        raise IdentityConflictError() from exc

            # 4. Create or update profile.
            if created:
                profile = ProfileService.create_profile(
                    user,
                    first_name=identity.first_name,
                    last_name=identity.last_name,
                )
            else:
                user = cls._update_verified_identity(user, identity)

                profile = ProfileService.get_profile(user)

                cls._seed_missing_profile_names(profile, identity)

            # 5. Generate JWT tokens.
            tokens = JwtService.create_tokens(user)

        return {
            "profile": profile,
            **tokens,
            "is_new_user": created,
        }

    @staticmethod
    def _update_verified_identity(user, identity):
        if not identity.email_verified or not identity.email:
            return user

        update_fields = []

        # Update verified email.
        if user.email != identity.email:
            user.email = identity.email
            update_fields.append("email")

        # Update verification status.
        if not user.is_verified:
            user.is_verified = True
            update_fields.append("is_verified")

        # Replace previous provider UID.
        if user.provider_uid != identity.provider_uid:
            user.provider_uid = identity.provider_uid
            update_fields.append("provider_uid")

        if update_fields:
            update_fields.append("updated_at")
            user.save(update_fields=update_fields)

        return user

    @staticmethod
    def _seed_missing_profile_names(profile, identity):
        changed_profile_fields = []
        changed_user_fields = []

        if not profile.first_name and identity.first_name:
            profile.first_name = identity.first_name
            changed_profile_fields.append("first_name")

            if not profile.user.first_name:
                profile.user.first_name = identity.first_name
                changed_user_fields.append("first_name")

        if not profile.last_name and identity.last_name:
            profile.last_name = identity.last_name
            changed_profile_fields.append("last_name")

            if not profile.user.last_name:
                profile.user.last_name = identity.last_name
                changed_user_fields.append("last_name")

        if changed_profile_fields:
            changed_profile_fields.append("updated_at")
            profile.save(update_fields=changed_profile_fields)

        if changed_user_fields:
            changed_user_fields.append("updated_at")
            profile.user.save(update_fields=changed_user_fields)
