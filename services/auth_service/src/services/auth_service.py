import logging
from datetime import datetime, timedelta
from uuid import UUID

from sqlalchemy.exc import IntegrityError

from core.exceptions import ApiException
from core.utils import get_current_utc_datetime, parse_error_code
from src.constants import (
    DUMMY_PASSWORD_HASH,
    EMAIL_VERIFICATION_TOKEN_EXPIRE_MINUTES,
    LONG_LOCKOUT_DURATION_MINUTES,
    MAX_FAILED_ATTEMPTS_BEFORE_LONG_LOCK,
    MAX_FAILED_ATTEMPTS_BEFORE_PERMANENT_LOCK,
    MAX_FAILED_ATTEMPTS_BEFORE_TEMP_LOCK,
    TEMP_LOCKOUT_DURATION_MINUTES,
)
from src.models import User
from src.repositories import (
    EmailVerificationRepository,
    RefreshTokenRepository,
    UserRepository,
)
from src.schemas import DeviceSession, LoginRequest, RegisterRequest
from src.settings import settings
from src.utils import generate_verification_token
from src.utils.device_fingerprint import (
    extract_device_info,
    generate_device_fingerprint,
)

from .email_service import EmailService
from .password_service import PasswordService
from .token_service import TokenService

logger = logging.getLogger(__name__)


class AuthService:
    """Service for authentication operations.

    This class implements business logic for user registration, login,
    refresh token management, and account management with proper validation
    and error handling.
    """

    def __init__(
        self,
        user_repository: UserRepository,
        refresh_token_repository: RefreshTokenRepository,
        password_service: PasswordService,
        token_service: TokenService,
        email_verification_repository: EmailVerificationRepository | None = None,
        email_service: EmailService | None = None,
        blacklist_service=None,  # Type hint: RedisBlacklistService | None
        audit_service=None,  # Type hint: AuditService | None
    ):
        """Initialize authentication service with repositories and services.

        Args:
            user_repository (UserRepository): Repository for user data access.
            refresh_token_repository (RefreshTokenRepository): Repository for
                refresh token data access.
            password_service (PasswordService): Service for password hashing and verification.
            token_service (TokenService): Service for JWT and token hashing operations.
            email_verification_repository (EmailVerificationRepository | None): Repository for
                email verification token data access. If None, email verification disabled.
            email_service (EmailService | None): Optional service for email operations.
                If provided, sends verification emails during registration.
            blacklist_service (RedisBlacklistService | None): Optional service for token
                blacklist management. If None, blacklist features are disabled (fail-open).
            audit_service (AuditService | None): Optional service for security audit logging.
                If None, audit features are disabled (fail-open).
        """
        self.user_repository = user_repository
        self.refresh_token_repository = refresh_token_repository
        self.password_service = password_service
        self.token_service = token_service
        self.email_verification_repository = email_verification_repository
        self.email_service = email_service
        self.blacklist_service = blacklist_service
        self.audit_service = audit_service

    async def register_user(self, register_data: RegisterRequest) -> User:
        """Register a new user account with atomic user + verification token creation.

        This method handles the complete user registration process including:
        - Password hashing (before transaction - expensive operation)
        - Atomic user creation + verification token creation
        - Database constraint validation (email/username uniqueness)
        - Email verification sending (async, best-effort, non-blocking)

        ATOMICITY IMPLEMENTATION:
        Since repositories auto-commit immediately, we use manual rollback pattern:
        1. Create user (commits immediately)
        2. Create verification token (commits immediately)
        3. If step 2 fails → rollback by deleting user from step 1
        4. Send email (best-effort, non-blocking - user can resend later)

        The method relies on database unique constraints rather than
        check-before-create pattern to prevent race conditions in concurrent
        registration scenarios.

        ALTERNATIVE PATTERN - Check-Before-Insert:
        Check-before-insert would be preferred over try-catch in scenarios like:
        - Multi-step workflows with expensive external API calls (payment processing,
          third-party integrations) where we want validation BEFORE incurring costs
        - Complex multi-table transactions requiring detailed validation feedback
          before ANY database writes occur (e.g., order processing with inventory,
          payment, shipping validations that need to fail fast with specific errors)
        - Batch operations where rollback of many records is costly

        User registration differs because:
        - Database uniqueness check has race condition (user could register between
          check and insert)
        - Single-table operation with simple rollback
        - Database constraints provide authoritative uniqueness enforcement

        Args:
            register_data (RegisterRequest): User registration data containing email,
                username, and password.

        Returns:
            User: Created user object with all database fields populated.

        Raises:
            ApiException: Error code 40001001 if email already exists.
            ApiException: Error code 40001002 if username already exists.
            ApiException: Error code 50001003 for database errors during user creation
                or verification token creation.
        """
        user = None
        verification_token = None

        try:
            # STEP 1: Hash password BEFORE transaction (expensive operation ~100-300ms)
            password_hash = self.password_service.hash_password(register_data.password)

            # STEP 2: Create user in database (commits immediately)
            user = await self.user_repository.create_user(
                email=register_data.email,
                username=register_data.username,
                password_hash=password_hash,
            )

            logger.info(
                f"User created - ID: {user.id}, Username: {user.username}, Email: {user.email}"
            )

            # STEP 3: Create verification token atomically (if repository available)
            # If this fails, we rollback by deleting the user
            if self.email_verification_repository:
                try:
                    # Generate verification token
                    verification_token = generate_verification_token()

                    # Calculate expiration time
                    expires_at = get_current_utc_datetime() + timedelta(
                        minutes=EMAIL_VERIFICATION_TOKEN_EXPIRE_MINUTES
                    )

                    # Store token in database (commits immediately)
                    await self.email_verification_repository.create_verification_token(
                        user_id=user.id,
                        email=user.email,
                        token=verification_token,
                        expires_at=expires_at,
                    )

                    logger.info(
                        f"Verification token created for user {user.id}, "
                        f"expires at {expires_at}"
                    )

                except Exception as token_error:
                    # ROLLBACK: Delete the user we just created
                    try:
                        await self.user_repository.delete_user(user.id)
                        logger.warning(
                            f"Rolled back user creation for {user.id} due to token creation failure"
                        )
                    except Exception as rollback_error:
                        logger.error(
                            f"CRITICAL: Failed to rollback user {user.id} after token error: {rollback_error!s}",
                            exc_info=True,
                        )

                    logger.error(
                        f"Verification token creation failed for user {user.id}: {token_error!s}",
                        exc_info=True,
                    )
                    raise ApiException(
                        **parse_error_code(50001003),
                        details={"error": "Failed to create verification token"},
                    ) from token_error

            # STEP 4: Send verification email (best-effort, non-blocking)
            # Email sending failure does NOT rollback user creation
            # User can request resend via /verify/send-email endpoint
            if self.email_service and verification_token:
                try:
                    await self.email_service.send_email_verification(
                        email=user.email,
                        verification_token=verification_token,
                        verification_url=settings.auth.email_verification_url,
                    )
                    logger.info(f"Verification email sent to {user.email}")
                except Exception as email_error:
                    # Log error but don't fail registration - user can resend later
                    logger.error(
                        f"Failed to send verification email during registration for user {user.id}: {email_error!s}",
                        exc_info=True,
                    )

            logger.info(
                f"User registration completed successfully - ID: {user.id}, "
                f"Username: {user.username}, Email: {user.email}"
            )

            return user

        except IntegrityError as e:
            # Handle database constraint violations (email/username uniqueness)
            logger.warning(
                f"Registration failed: database constraint violation - {e!s}"
            )
            error_msg = str(e.orig).lower() if hasattr(e, "orig") else str(e).lower()

            # Check which constraint was violated
            if "email" in error_msg or "users_email_key" in error_msg:
                logger.warning("Registration failed: email already exists")
                raise ApiException(
                    **parse_error_code(40001001),
                    details={"field": "email"},
                ) from e
            elif "username" in error_msg or "users_username_key" in error_msg:
                logger.warning("Registration failed: username already exists")
                raise ApiException(
                    **parse_error_code(40001002),
                    details={"field": "username"},
                ) from e
            else:
                # Unknown constraint violation
                logger.error(f"Unknown database constraint violation: {error_msg}")
                raise ApiException(
                    **parse_error_code(50001003),
                    details={"error": "Database constraint violation"},
                ) from e

        except ApiException:
            # Re-raise ApiException (already handled above)
            raise

        except Exception as e:
            # Handle unexpected errors
            logger.error(f"Unexpected error during registration: {e!s}", exc_info=True)
            raise ApiException(
                **parse_error_code(50001003),
                details={"error": "Internal server error"},
            ) from e

    async def login_user(  # noqa: PLR0912
        self,
        login_data: LoginRequest,
        device_info: str,
        ip_address: str | None = None,
    ) -> tuple[User, str, str, int]:
        """Authenticate user and generate JWT tokens with SECURE validation order.

        SECURITY-CRITICAL IMPLEMENTATION:
        This method implements the secure validation order to prevent user enumeration:
        1. Find user (constant-time lookup)
        2. Verify password (ALWAYS, constant-time)
        3. If password WRONG → increment failed_attempts, return GENERIC error
        4. If password CORRECT → check account lockout
        5. Then check email verification
        6. Then check account active status
        7. Finally generate tokens

        This order ensures attackers cannot determine:
        - Whether an account exists
        - Whether the account is locked
        - Whether the email is verified
        - Whether the account is active
        ...until they provide the correct password.

        Args:
            login_data (LoginRequest): User login credentials containing identifier
                (email or username) and password.
            device_info (str): User-Agent string for device identification.
            ip_address (str | None): IP address of the login request.

        Returns:
            tuple[User, str, str, int]: A tuple containing:
                - user: Authenticated user object
                - access_token: JWT access token string
                - refresh_token: JWT refresh token string (plain, not hashed)
                - expires_in: Access token expiration time in seconds

        Raises:
            ApiException: Error code 40103001 for ALL authentication failures
                (generic message to prevent user enumeration).
            ApiException: Error code 40103006 if email verification required
                (only after password verified).
            ApiException: Error code 40103007 if account disabled
                (only after password verified).
            ApiException: Error code 40103008 if account locked
                (only after password verified).
            ApiException: Error code 50001002 for unexpected authentication errors.
        """
        try:
            # STEP 1: Find user by email or username (constant-time lookup)
            identifier = login_data.identifier

            if "@" in identifier:
                user = await self.user_repository.get_user_by_email(identifier)
            else:
                user = await self.user_repository.get_user_by_username(identifier)

            # STEP 2: Verify password (ALWAYS perform verification, constant-time)
            # This prevents timing attacks that could reveal if user exists
            if not user:
                # User doesn't exist - verify against dummy hash to maintain constant time
                self.password_service.verify_password(
                    login_data.password, DUMMY_PASSWORD_HASH
                )
                logger.warning("Login failed: invalid credentials (user not found)")
                raise ApiException(
                    **parse_error_code(40103001),  # Generic error
                )

            # User exists - verify against actual password hash
            password_valid = self.password_service.verify_password(
                login_data.password, user.password_hash
            )

            # STEP 3: If password is WRONG, increment failed_attempts and return
            # BEFORE checking any account status
            if not password_valid:
                # Increment failed attempts counter
                await self._increment_failed_attempts(user)

                logger.warning(
                    f"Login failed: invalid password for user {user.id} "
                    f"(attempts: {user.failed_attempts + 1})"
                )
                raise ApiException(
                    **parse_error_code(40103001),  # Generic error
                )

            # ===== PASSWORD IS CORRECT - Now check authorization/account status =====

            # STEP 4: Check if account is temporarily or permanently locked
            now = get_current_utc_datetime()

            # Check permanent lock (20+ failed attempts)
            if user.failed_attempts >= MAX_FAILED_ATTEMPTS_BEFORE_PERMANENT_LOCK:
                logger.warning(
                    f"Login blocked: user {user.id} permanently locked "
                    f"({user.failed_attempts} failed attempts)"
                )
                raise ApiException(**parse_error_code(40103008))

            # Check temporary lock
            if user.locked_until and user.locked_until > now:
                remaining_seconds = int((user.locked_until - now).total_seconds())
                logger.warning(
                    f"Login blocked: user {user.id} temporarily locked for "
                    f"{remaining_seconds} more seconds"
                )
                raise ApiException(**parse_error_code(40103008))

            # If lockout expired, reset failed attempts
            if user.locked_until and user.locked_until <= now:
                await self.user_repository.reset_failed_attempts(user.id)
                user.failed_attempts = 0
                user.locked_until = None

            # STEP 5: Check if email is verified
            if not user.is_verified:
                logger.warning(f"Login blocked: email not verified for user {user.id}")
                raise ApiException(**parse_error_code(40103006))

            # STEP 6: Check if account is active
            if not user.is_active:
                logger.warning(f"Login blocked: account disabled for user {user.id}")
                raise ApiException(**parse_error_code(40103007))

            # ===== All checks passed - Generate tokens and create session =====

            # Reset failed_attempts counter on successful login
            if user.failed_attempts > 0:
                await self.user_repository.reset_failed_attempts(user.id)

            # Update last login tracking
            await self.user_repository.update_last_login(
                user.id, ip_address or "unknown"
            )

            # Generate device fingerprint for new device detection
            device_fingerprint = generate_device_fingerprint(device_info)

            # Check if this is a new device (security monitoring)
            is_new_device = (
                not await self.refresh_token_repository.device_fingerprint_exists(
                    user.id, device_fingerprint
                )
            )

            # Generate JWT tokens
            access_token, refresh_token, access_exp, refresh_exp = (
                self.token_service.create_token_pair(user.id, user.email, user.username)
            )

            # Hash refresh token using HMAC-SHA256 for fast O(1) lookup
            token_hash = self.token_service.hash_token(refresh_token)

            # Store refresh token in database for session management
            await self.refresh_token_repository.create_refresh_token(
                user_id=user.id,
                token_hash=token_hash,
                device_info=device_info,
                device_fingerprint=device_fingerprint,
                ip_address=ip_address,
                expires_at=refresh_exp,
            )

            # Send new device email alert (async, non-blocking)
            if is_new_device and self.email_service:
                try:
                    device_info_parsed = extract_device_info(device_info)
                    login_time = get_current_utc_datetime().isoformat()

                    await self.email_service.send_new_device_alert(
                        email=user.email,
                        username=user.username,
                        device_info=device_info_parsed,
                        ip_address=ip_address or "Unknown",
                        login_time=login_time,
                    )
                    logger.info(
                        f"New device alert sent to user {user.id} - "
                        f"Device: {device_info_parsed.get('device_type')}, "
                        f"Browser: {device_info_parsed.get('browser')}"
                    )
                except Exception as email_error:
                    # Log error but don't fail login - email is best-effort
                    logger.error(
                        f"Failed to send new device alert for user {user.id}: {email_error!s}",
                        exc_info=True,
                    )

            now = get_current_utc_datetime()
            expires_in = int((access_exp - now).total_seconds())

            logger.info(
                f"User login successful - ID: {user.id}, Username: {user.username}, "
                f"Device: {device_info[:50]}, IP: {ip_address}, New Device: {is_new_device}"
            )

            return user, access_token, refresh_token, expires_in

        except ApiException:
            # Re-raise ApiException to be handled by global handler
            raise

        except Exception as e:
            # Handle unexpected errors
            logger.error(f"Unexpected error during login: {e!s}", exc_info=True)
            raise ApiException(
                **parse_error_code(50001002),
                details={"error": "Internal server error"},
            ) from e

    async def _increment_failed_attempts(self, user: User) -> None:
        """Increment failed login attempts and apply progressive lockout.

        This method implements a progressive lockout strategy:
        - Attempts 1-4: No lockout (just increment counter)
        - Attempts 5-9: 5 minute temporary lockout
        - Attempts 10-19: 1 hour lockout
        - Attempts 20+: Permanent lockout (manual unlock required)

        Args:
            user (User): User object to update.

        Returns:
            None

        Side Effects:
            - Increments user.failed_attempts in database
            - Sets user.locked_until if lockout threshold reached
            - Logs security event
        """
        new_count = user.failed_attempts + 1
        now = get_current_utc_datetime()

        # Determine lockout duration based on attempt count
        locked_until = None
        if new_count >= MAX_FAILED_ATTEMPTS_BEFORE_LONG_LOCK:
            # 10+ attempts: 1 hour lockout
            locked_until = now + timedelta(minutes=LONG_LOCKOUT_DURATION_MINUTES)
        elif new_count >= MAX_FAILED_ATTEMPTS_BEFORE_TEMP_LOCK:
            # 5-9 attempts: 5 minute lockout
            locked_until = now + timedelta(minutes=TEMP_LOCKOUT_DURATION_MINUTES)

        # Update database
        await self.user_repository.increment_failed_attempts(
            user_id=user.id, locked_until=locked_until
        )

        # Log security event
        if locked_until:
            logger.warning(
                f"Account locked for user {user.id}: {new_count} failed attempts, "
                f"locked until {locked_until}"
            )
        else:
            logger.info(
                f"Failed login attempt #{new_count} for user {user.id} "
                f"(no lockout yet)"
            )

    async def refresh_access_token(  # noqa: PLR0912
        self,
        refresh_token: str,
        device_info: str,
        ip_address: str | None = None,
    ) -> tuple[str, str, int]:
        """Refresh access token using refresh token with token rotation.

        This method implements secure token refresh with rotation:
        - Validates refresh token from JWT and database
        - Revokes old refresh token
        - Issues new access and refresh tokens
        - Updates session tracking information

        Token rotation ensures that each refresh token can only be used once,
        improving security by detecting token theft/replay attacks.

        Input:
        - refresh_token (str): Current refresh token (plain JWT)
        - device_info (str): User-Agent string for device identification
        - ip_address (str | None): IP address of the refresh request

        Output:
        - tuple[str, str, int]: New access token, new refresh token, expires_in seconds

        Exceptions:
        - ApiException (40103004): Invalid or expired refresh token
        - ApiException (40103005): Refresh token has been revoked
        - ApiException (50003005): Unexpected error during token refresh
        """
        try:
            # Verify JWT refresh token structure and signature
            token_payload = self.token_service.verify_token(refresh_token, "refresh")
            if not token_payload:
                logger.warning(
                    "Refresh token validation failed: invalid token structure"
                )
                raise ApiException(**parse_error_code(40103004))

            # Hash the refresh token for database lookup
            # Using HMAC-SHA256 for deterministic, fast O(1) lookup
            # This replaces the previous O(n) approach with bcrypt verification
            token_hash = self.token_service.hash_token(refresh_token)

            # Look up token by hash - O(1) with database index
            # This replaces fetching all user tokens and doing O(n) bcrypt verifications
            matching_token = (
                await self.refresh_token_repository.get_refresh_token_by_hash(
                    token_hash
                )
            )

            if not matching_token:
                logger.warning(
                    f"Refresh token not found in database for user {token_payload.sub}"
                )
                raise ApiException(**parse_error_code(40103004))

            # Check if token is revoked (already checked in get_refresh_token_by_hash)
            # but keeping explicit check for clarity
            if matching_token.is_revoked:
                logger.warning(
                    f"Attempted use of revoked refresh token for user {token_payload.sub}"
                )

                # Log security event: revoked token reuse attempt (if audit enabled)
                if self.audit_service:
                    try:
                        # Note: We don't have ip_address in this context, but we log the attempt
                        await self.audit_service.log_revoked_token_reuse(
                            user_id=token_payload.sub,
                            token_hash=token_hash,
                            ip_address=None,
                        )
                    except Exception as audit_error:
                        logger.error(
                            f"Failed to log revoked token reuse: {audit_error!s}",
                            exc_info=True,
                        )

                raise ApiException(**parse_error_code(40103005))

            # Check if user is blacklisted (logout-all scenario) BEFORE generating new tokens
            if self.blacklist_service:
                user_id_str = token_payload.sub
                if await self.blacklist_service.is_user_blacklisted(user_id_str):
                    logger.warning(
                        f"Refresh token for blacklisted user: user={user_id_str} (logout-all)"
                    )
                    raise ApiException(**parse_error_code(40103005))

            # Generate new token pair BEFORE revoking old token
            # This ensures we have new tokens ready if database operations succeed
            user_id = UUID(token_payload.sub)
            new_access_token, new_refresh_token, access_exp, refresh_exp = (
                self.token_service.create_token_pair(
                    user_id, token_payload.email, token_payload.username
                )
            )

            # Hash new refresh token using HMAC-SHA256
            new_token_hash = self.token_service.hash_token(new_refresh_token)

            # Generate device fingerprint (reuse existing if same device)
            device_fingerprint = generate_device_fingerprint(device_info)

            # Atomic token rotation: Create new token first, then revoke old one
            # This order prevents the case where old token is revoked but new token
            # isn't stored (e.g., due to database error)
            #
            # Race condition handling:
            # 1. If create fails: old token still valid, user can retry
            # 2. If revoke fails after create: we rollback by deleting the new token
            #    to maintain consistency (user keeps old token, can retry)
            new_token_created = False
            try:
                # Step 1: Create new refresh token
                await self.refresh_token_repository.create_refresh_token(
                    user_id=user_id,
                    token_hash=new_token_hash,
                    device_info=device_info,
                    device_fingerprint=device_fingerprint,
                    ip_address=ip_address,
                    expires_at=refresh_exp,
                )
                new_token_created = True

                # Step 2: Revoke old refresh token (token rotation)
                revoked = await self.refresh_token_repository.revoke_token(token_hash)

                if not revoked:
                    # Old token wasn't revoked (shouldn't happen, but handle it)
                    logger.error(
                        f"Failed to revoke old token during rotation for user {user_id}. "
                        f"Rolling back new token creation."
                    )
                    # Rollback: Delete the newly created token
                    await self.refresh_token_repository.revoke_token(new_token_hash)
                    raise ApiException(**parse_error_code(50003005))

            except ApiException:
                # If we created the new token but something failed after,
                # rollback by deleting it
                if new_token_created:
                    try:
                        await self.refresh_token_repository.revoke_token(new_token_hash)
                        logger.warning(
                            f"Rolled back new token creation for user {user_id} "
                            f"due to error during token rotation"
                        )
                    except Exception as rollback_error:
                        logger.error(
                            f"Failed to rollback new token: {rollback_error!s}",
                            exc_info=True,
                        )
                raise

            except Exception as e:
                # Unexpected error during token rotation
                logger.error(
                    f"Unexpected error during token rotation for user {user_id}: {e!s}",
                    exc_info=True,
                )
                # Rollback if we created the new token
                if new_token_created:
                    try:
                        await self.refresh_token_repository.revoke_token(new_token_hash)
                        logger.warning(
                            f"Rolled back new token creation for user {user_id} "
                            f"due to unexpected error"
                        )
                    except Exception as rollback_error:
                        logger.error(
                            f"Failed to rollback new token: {rollback_error!s}",
                            exc_info=True,
                        )
                raise ApiException(**parse_error_code(50003005)) from e

            now = get_current_utc_datetime()
            expires_in = int((access_exp - now).total_seconds())

            # Update last_used_at timestamp for the new refresh token (session tracking)
            # This is a best-effort update - don't fail refresh if it errors
            try:
                # Find the newly created token and update its last_used_at
                new_token_record = (
                    await self.refresh_token_repository.get_refresh_token_by_hash(
                        new_token_hash
                    )
                )
                if new_token_record:
                    # Update the last_used_at timestamp
                    await self.refresh_token_repository.update_last_used_at(
                        new_token_record.id
                    )
            except Exception as update_error:
                # Log error but don't fail the refresh operation
                logger.warning(
                    f"Failed to update last_used_at for refresh token: {update_error!s}",
                    extra={"user_id": str(user_id)},
                )

            logger.info(
                f"Access token refreshed for user {user_id}, Device: {device_info[:50]}"
            )

            return new_access_token, new_refresh_token, expires_in

        except ApiException:
            # Re-raise ApiException to be handled by global handler
            raise

        except Exception as e:
            # Handle unexpected errors
            logger.error(f"Unexpected error during token refresh: {e!s}", exc_info=True)
            raise ApiException(
                **parse_error_code(50003005),
                details={"error": "Internal server error"},
            ) from e

    async def logout_device(
        self, refresh_token: str, access_token: str | None = None
    ) -> bool:
        """Logout from specific device by revoking refresh token and blacklisting access token.

        Input:
        - refresh_token (str): Refresh token to revoke (plain JWT)
        - access_token (str | None): Optional access token to blacklist (plain JWT)

        Output:
        - bool: True if token was revoked successfully

        Exceptions:
        - ApiException (40103004): Invalid or expired refresh token
        - ApiException (50003004): Unexpected error during logout
        """
        try:
            # Verify JWT refresh token
            token_payload = self.token_service.verify_token(refresh_token, "refresh")
            if not token_payload:
                logger.warning("Logout failed: invalid refresh token")
                raise ApiException(**parse_error_code(40103004))

            # Hash the refresh token for O(1) database lookup
            token_hash = self.token_service.hash_token(refresh_token)

            # Look up token by hash - O(1) with database index
            matching_token = (
                await self.refresh_token_repository.get_refresh_token_by_hash(
                    token_hash
                )
            )

            if not matching_token:
                logger.warning(
                    f"Refresh token not found in database for user {token_payload.sub}"
                )
                raise ApiException(**parse_error_code(40103004))

            # Revoke the refresh token in database
            revoked = await self.refresh_token_repository.revoke_token(token_hash)

            # Blacklist the access token if provided (prevent immediate reuse)
            if access_token and self.blacklist_service:
                try:
                    # Verify and decode access token to get expiration
                    access_payload = self.token_service.verify_token(
                        access_token, "access"
                    )
                    if access_payload:
                        # Hash access token
                        access_token_hash = self.token_service.hash_token(access_token)

                        # Decode token to get expiration time
                        decoded = self.token_service.decode_token(access_token)
                        exp_timestamp = decoded.get("exp")
                        expires_at = datetime.fromtimestamp(exp_timestamp)

                        # Blacklist the access token with its natural expiration
                        await self.blacklist_service.blacklist_token(
                            access_token_hash, expires_at
                        )

                        logger.info(
                            f"Access token blacklisted for user {token_payload.sub}, "
                            f"Token: {access_token_hash[:8]}..."
                        )
                except Exception as blacklist_error:
                    # Log error but don't fail logout (best-effort)
                    logger.warning(
                        f"Failed to blacklist access token during logout: {blacklist_error!s}",
                        exc_info=True,
                        extra={"user_id": token_payload.sub},
                    )

            if revoked:
                logger.info(
                    f"Device logout successful for user {token_payload.sub}, "
                    f"Device: {matching_token.device_info[:50]}"
                )

            return revoked

        except ApiException:
            # Re-raise ApiException to be handled by global handler
            raise

        except Exception as e:
            # Handle unexpected errors
            logger.error(f"Unexpected error during device logout: {e!s}", exc_info=True)
            raise ApiException(
                **parse_error_code(50003004),
                details={"error": "Internal server error"},
            ) from e

    async def logout_all_devices(
        self, user_id: UUID, ip_address: str | None = None
    ) -> int:
        """Logout from all devices by revoking all user's refresh tokens with distributed lock.

        This method implements a race-condition-safe logout-all operation using:
        1. Distributed lock to prevent concurrent logout-all requests
        2. User-level blacklist for immediate token invalidation
        3. Database token revocation for persistent state
        4. Security audit logging for monitoring

        Input:
        - user_id (UUID): User's unique identifier
        - ip_address (str | None): IP address of the request (for audit logging)

        Output:
        - int: Number of sessions/tokens that were revoked

        Exceptions:
        - ApiException (50003007): Unexpected error during logout
        - TimeoutError: If distributed lock cannot be acquired (re-wrapped as ApiException)
        """
        try:
            # Get distributed lock to prevent race conditions on concurrent logout-all
            # Only lock if we have Redis/blacklist service (otherwise skip)
            if self.blacklist_service:
                from src.dependencies.redis import get_redis  # noqa: PLC0415
                from src.utils import DistributedLock  # noqa: PLC0415

                try:
                    redis = await get_redis()
                    lock = DistributedLock(
                        redis, key=f"user:{user_id}:logout-all", timeout=10
                    )

                    # Acquire lock for critical section
                    async with lock.acquire():
                        # CRITICAL SECTION: Blacklist + Database revocation
                        revoked_count = await self._logout_all_devices_locked(
                            user_id, ip_address
                        )
                except TimeoutError as timeout_error:
                    logger.error(
                        f"Failed to acquire lock for logout-all for user {user_id}: {timeout_error!s}. "
                        f"Another logout-all operation may be in progress."
                    )
                    raise ApiException(
                        **parse_error_code(50003007),
                        details={"error": "Another logout operation in progress"},
                    ) from timeout_error
                except Exception as lock_error:
                    # If lock fails, fall back to no-lock operation (best-effort)
                    logger.warning(
                        f"Distributed lock failed for logout-all for user {user_id}: {lock_error!s}. "
                        f"Proceeding without lock (race condition possible).",
                        exc_info=True,
                    )
                    revoked_count = await self._logout_all_devices_locked(
                        user_id, ip_address
                    )
            else:
                # No blacklist service - just revoke tokens directly
                revoked_count = await self._logout_all_devices_locked(
                    user_id, ip_address
                )

            logger.info(
                f"Logout from all devices successful for user {user_id}, "
                f"Sessions revoked: {revoked_count}"
            )

            return revoked_count

        except ApiException:
            # Re-raise ApiException
            raise

        except Exception as e:
            # Handle unexpected errors
            logger.error(
                f"Unexpected error during logout all devices: {e!s}", exc_info=True
            )
            raise ApiException(
                **parse_error_code(50003007),
                details={"error": "Internal server error"},
            ) from e

    async def _logout_all_devices_locked(
        self, user_id: UUID, ip_address: str | None = None
    ) -> int:
        """Internal method for logout-all logic (called within distributed lock).

        This method should only be called from logout_all_devices() within a
        distributed lock context. It performs the actual blacklist and revocation.

        Input:
        - user_id (UUID): User's unique identifier
        - ip_address (str | None): IP address of the request

        Output:
        - int: Number of sessions revoked

        Exceptions:
        - May raise exceptions that will be handled by caller
        """
        # Step 1: Get longest-lived token expiration for user-level blacklist TTL
        user_tokens = await self.refresh_token_repository.get_user_refresh_tokens(
            user_id
        )

        # Find the token with the latest expiration
        max_expires_at = get_current_utc_datetime()
        for token in user_tokens:
            if token.expires_at and token.expires_at > max_expires_at:
                max_expires_at = token.expires_at

        # Step 2: Blacklist user in Redis BEFORE revoking tokens in database
        # This ensures immediate invalidation even if database revocation is slow
        if self.blacklist_service:
            try:
                await self.blacklist_service.blacklist_user_tokens(
                    str(user_id), max_expires_at
                )
                logger.info(
                    f"User {user_id} blacklisted until {max_expires_at} (logout-all)"
                )
            except Exception as blacklist_error:
                # Log error but continue with database revocation (best-effort)
                logger.error(
                    f"Failed to blacklist user {user_id}: {blacklist_error!s}",
                    exc_info=True,
                )

        # Step 3: Revoke all user's refresh tokens in database
        revoked_count = await self.refresh_token_repository.revoke_all_user_tokens(
            user_id
        )

        # Step 4: Log security audit event
        if self.audit_service:
            try:
                await self.audit_service.log_logout_all_request(
                    str(user_id), ip_address
                )
            except Exception as audit_error:
                # Log error but don't fail operation (audit is best-effort)
                logger.error(
                    f"Failed to log logout-all audit for user {user_id}: {audit_error!s}",
                    exc_info=True,
                )

        return revoked_count

    async def get_active_sessions(self, user_id: UUID) -> list[DeviceSession]:
        """Get list of active sessions/devices for user.

        Input:
        - user_id (UUID): User's unique identifier

        Output:
        - list[DeviceSession]: List of active device sessions with tracking info

        Exceptions:
        - ApiException (50003006): Unexpected error during session retrieval
        """
        try:
            # Get all active refresh tokens for user
            refresh_tokens = (
                await self.refresh_token_repository.get_user_refresh_tokens(user_id)
            )

            # Convert to DeviceSession schema with ID included
            sessions = [
                DeviceSession(
                    id=rt.id,
                    device_info=rt.device_info,
                    ip_address=rt.ip_address,
                    last_used_at=rt.last_used_at,
                    created_at=rt.created_at,
                )
                for rt in refresh_tokens
            ]

            logger.info(
                f"Active sessions retrieved for user {user_id}, Count: {len(sessions)}"
            )

            return sessions

        except Exception as e:
            # Handle unexpected errors
            logger.error(
                f"Unexpected error during session retrieval: {e!s}", exc_info=True
            )
            raise ApiException(
                **parse_error_code(50003006),
                details={"error": "Internal server error"},
            ) from e

    async def revoke_session_by_id(self, session_id: UUID, user_id: UUID) -> bool:
        """Revoke a specific session by its ID for authenticated user.

        This method allows users to revoke a specific session/device by its
        unique identifier. Authorization check ensures users can only revoke
        their own sessions.

        Input:
        - session_id (UUID): Session/token unique identifier to revoke
        - user_id (UUID): Authenticated user's unique identifier (for authorization)

        Output:
        - bool: True if session was revoked successfully

        Exceptions:
        - ApiException (40403001): Session not found or already revoked
        - ApiException (50003008): Unexpected error during session revocation
        """
        try:
            # Revoke token by ID with user authorization check
            revoked = await self.refresh_token_repository.revoke_token_by_id(
                session_id, user_id
            )

            if not revoked:
                logger.warning(
                    f"Session revocation failed: session {session_id} not found "
                    f"for user {user_id} or already revoked"
                )
                raise ApiException(**parse_error_code(40403001))

            logger.info(
                f"Session revoked successfully for user {user_id}, "
                f"Session ID: {session_id}"
            )

            return revoked

        except ApiException:
            # Re-raise ApiException to be handled by global handler
            raise

        except Exception as e:
            # Handle unexpected errors
            logger.error(
                f"Unexpected error during session revocation: {e!s}", exc_info=True
            )
            raise ApiException(
                **parse_error_code(50003008),
                details={"error": "Internal server error"},
            ) from e
