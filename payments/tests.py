import hashlib
import hmac
from unittest.mock import Mock, patch

from django.test import SimpleTestCase, override_settings

from razorpay.errors import BadRequestError

from .services import (
    PaymentGatewayError,
    create_razorpay_order,
    generate_qr_code_base64,
    verify_payment_signature,
)


class PaymentServiceTests(SimpleTestCase):
    @override_settings(RAZORPAY_KEY_SECRET='test-secret')
    def test_verify_payment_signature(self):
        message = b'order_123|pay_123'
        signature = hmac.new(b'test-secret', message, hashlib.sha256).hexdigest()

        self.assertTrue(verify_payment_signature('order_123', 'pay_123', signature))
        self.assertFalse(verify_payment_signature('order_123', 'pay_123', 'invalid'))

    def test_generate_qr_code_base64(self):
        encoded = generate_qr_code_base64('member-id')

        self.assertTrue(encoded.startswith('iVBOR'))

    @override_settings(RAZORPAY_KEY_ID='', RAZORPAY_KEY_SECRET='')
    def test_create_order_rejects_missing_credentials(self):
        with self.assertRaisesMessage(PaymentGatewayError, 'credentials are not configured'):
            create_razorpay_order(500)

    @override_settings(RAZORPAY_KEY_ID='rzp_test_key', RAZORPAY_KEY_SECRET='secret')
    @patch('payments.services.get_razorpay_client')
    def test_create_order_translates_authentication_error(self, get_client):
        client = Mock()
        client.order.create.side_effect = BadRequestError('Authentication failed')
        get_client.return_value = client

        with self.assertRaisesMessage(PaymentGatewayError, 'authentication failed'):
            create_razorpay_order(500)
