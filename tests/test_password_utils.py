
import unittest

from src.password_utils import hash_password, verify_password


class TestPasswordUtils(unittest.TestCase):

    def test_hash_password_generates_hash(self):
        password_hash = hash_password("DemoPassword123!")

        self.assertTrue(
            password_hash.startswith("pbkdf2_sha256$")
        )

    def test_correct_password_is_accepted(self):
        password_hash = hash_password("DemoPassword123!")

        self.assertTrue(
            verify_password("DemoPassword123!", password_hash)
        )

    def test_wrong_password_is_rejected(self):
        password_hash = hash_password("DemoPassword123!")

        self.assertFalse(
            verify_password("WrongPassword!", password_hash)
        )

    def test_same_password_generates_different_hashes(self):
        hash1 = hash_password("DemoPassword123!")
        hash2 = hash_password("DemoPassword123!")

        self.assertNotEqual(hash1, hash2)

    def test_empty_password_is_rejected(self):
        with self.assertRaises(ValueError):
            hash_password("")

    def test_invalid_hash_is_rejected(self):
        self.assertFalse(
            verify_password("DemoPassword123!", "invalid_hash")
        )


if __name__ == "__main__":
    unittest.main()
