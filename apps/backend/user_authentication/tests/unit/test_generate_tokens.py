
import unittest

from repo_configuration.config import ConfigurationRepository

from user_authentication.domain.application.interfaces.token_data import TokenDataInterface
from user_authentication.domain.application.usecases.generate_tokens import GenerateTokenUseCase


class GenerateTokenUseCaseTests(unittest.TestCase):

    def setUp(self):
        ConfigurationRepository.reset_memory_repositories()

        self.authentication_repository = ConfigurationRepository.user_authentication_repository()

        self.use_case = GenerateTokenUseCase(
            self.authentication_repository
        )

    def test_generate_tokens_returns_token_data_interface(self):
        result = self.use_case.generate_tokens(1)

        self.assertIsInstance(result, TokenDataInterface)

    def test_generates_access_token(self):
        result = self.use_case.generate_tokens(1)

        self.assertIsNotNone(result.access)
        self.assertTrue(result.access)

    def test_generates_refresh_token(self):
        result = self.use_case.generate_tokens(1)

        self.assertIsNotNone(result.refresh)
        self.assertTrue(result.refresh)

    def test_generates_different_access_and_refresh_tokens(self):
        result = self.use_case.generate_tokens(1)

        self.assertNotEqual(result.access, result.refresh)

    def test_returns_token_expiry(self):
        result = self.use_case.generate_tokens(1)

        self.assertIsInstance(result.expires_in, int)
        self.assertGreater(result.expires_in, 0)

    def test_access_token_belongs_to_given_user(self):
        user_id = 25

        result = self.use_case.generate_tokens(user_id)

        verified_user_id = self.authentication_repository.verify_access_token(
            result.access
        )

        self.assertEqual(verified_user_id, user_id)

    def test_refresh_token_generates_new_access_token(self):
        user_id = 25

        result = self.use_case.generate_tokens(user_id)

        refreshed_tokens = self.authentication_repository.refresh_access_token(
            result.refresh
        )

        self.assertIsNotNone(refreshed_tokens)
        self.assertTrue(refreshed_tokens["access"])
        self.assertEqual(refreshed_tokens["expires_in"], result.expires_in)

    def tearDown(self):
        ConfigurationRepository.reset_memory_repositories()


if __name__ == "__main__":
    unittest.main()
