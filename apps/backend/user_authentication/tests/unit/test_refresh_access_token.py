
import unittest

from repo_configuration.config import ConfigurationRepository

from user_authentication.domain.application.interfaces.token_data import TokenDataInterface
from user_authentication.domain.application.usecases.refresh_access_token import RefreshAccessTokenUseCase

from common.exceptions.validation_error import ValidationError


class RefreshAccessTokenUseCaseTests(unittest.TestCase):

    def setUp(self):
        ConfigurationRepository.reset_memory_repositories()

        self.authentication_repository = ConfigurationRepository.user_authentication_repository()

        self.use_case = RefreshAccessTokenUseCase(
            self.authentication_repository
        )

        self.user_id = 1

        tokens = self.authentication_repository.generate_tokens(
            self.user_id
        )

        self.refresh_token = tokens["refresh"]

    # --------------------------------------------------
    # Successful Token Refresh
    # --------------------------------------------------

    def test_refresh_access_token_successfully(self):
        result = self.use_case.refresh_access_token(
            self.refresh_token
        )

        self.assertIsInstance(result, TokenDataInterface)

    def test_returns_new_access_token(self):
        result = self.use_case.refresh_access_token(
            self.refresh_token
        )

        self.assertIsNotNone(result.access)
        self.assertTrue(result.access)

    def test_returns_token_expiry(self):
        result = self.use_case.refresh_access_token(
            self.refresh_token
        )

        self.assertIsInstance(result.expires_in, int)
        self.assertGreater(result.expires_in, 0)

    def test_generated_access_token_belongs_to_original_user(self):
        result = self.use_case.refresh_access_token(
            self.refresh_token
        )

        verified_user_id = self.authentication_repository.verify_access_token(
            result.access
        )

        self.assertEqual(verified_user_id, self.user_id)

    def test_generates_new_access_token(self):
        result = self.use_case.refresh_access_token(
            self.refresh_token
        )

        self.assertNotEqual(result.access, self.refresh_token)

    def test_refresh_token_remains_valid_after_refresh(self):
        result = self.use_case.refresh_access_token(
            self.refresh_token
        )

        self.assertIsNotNone(result.access)

        refreshed_again = self.use_case.refresh_access_token(
            self.refresh_token
        )

        self.assertIsInstance(refreshed_again, TokenDataInterface)

    # --------------------------------------------------
    # Invalid Refresh Token
    # --------------------------------------------------

    def test_rejects_missing_refresh_token(self):
        with self.assertRaises(ValidationError):
            self.use_case.refresh_access_token(None)

    def test_rejects_empty_refresh_token(self):
        with self.assertRaises(ValidationError):
            self.use_case.refresh_access_token("")

    def test_rejects_whitespace_refresh_token(self):
        with self.assertRaises(ValidationError):
            self.use_case.refresh_access_token("   ")

    def test_rejects_invalid_refresh_token(self):
        with self.assertRaises(ValidationError):
            self.use_case.refresh_access_token(
                "invalid_refresh_token"
            )

    def test_rejects_access_token_as_refresh_token(self):
        tokens = self.authentication_repository.generate_tokens(
            self.user_id
        )

        with self.assertRaises(ValidationError):
            self.use_case.refresh_access_token(
                tokens["access"]
            )

    def test_rejects_blacklisted_refresh_token(self):
        self.authentication_repository.blacklist_refresh_token(
            self.refresh_token
        )

        with self.assertRaises(ValidationError):
            self.use_case.refresh_access_token(
                self.refresh_token
            )

    # --------------------------------------------------
    # Cleanup
    # --------------------------------------------------

    def tearDown(self):
        ConfigurationRepository.reset_memory_repositories()


if __name__ == "__main__":
    unittest.main()
