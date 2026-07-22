import unittest

from app import app


class AuthUiTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_login_page_does_not_show_social_or_forgot_password_links(self):
        response = self.client.get('/login')
        self.assertEqual(response.status_code, 200)
        body = response.get_data(as_text=True)
        self.assertNotIn('/social_auth', body)
        self.assertNotIn('Continue with Google', body)
        self.assertNotIn('Forgot Password?', body)
        self.assertNotIn('/request_otp', body)
        self.assertNotIn('/otp_login', body)
        self.assertNotIn('Verify OTP', body)
        self.assertNotIn('Send OTP', body)

    def test_register_page_does_not_show_social_sign_in(self):
        response = self.client.get('/register')
        self.assertEqual(response.status_code, 200)
        body = response.get_data(as_text=True)
        self.assertNotIn('/social_auth', body)
        self.assertNotIn('Sign up with Google', body)


if __name__ == '__main__':
    unittest.main()
