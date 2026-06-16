import base64
import hashlib
import hmac
import io

import qrcode
import razorpay
from django.conf import settings
from razorpay.errors import BadRequestError, GatewayError, ServerError


class PaymentGatewayError(Exception):
    """A safe, user-facing error raised when Razorpay cannot create an order."""


def get_razorpay_client():
    return razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))


def create_razorpay_order(amount_inr, currency='INR'):
    if not settings.RAZORPAY_KEY_ID or not settings.RAZORPAY_KEY_SECRET:
        raise PaymentGatewayError('Razorpay credentials are not configured.')

    try:
        return get_razorpay_client().order.create({
            'amount': int(amount_inr * 100),
            'currency': currency,
            'payment_capture': 1,
        })
    except BadRequestError as exc:
        message = str(exc)
        if 'authentication' in message.lower():
            raise PaymentGatewayError(
                'Razorpay authentication failed. Update the server with a matching Key ID and Key Secret.'
            ) from exc
        raise PaymentGatewayError(f'Razorpay rejected the order: {message}') from exc
    except (GatewayError, ServerError) as exc:
        raise PaymentGatewayError(
            'Razorpay is temporarily unavailable. Please try again shortly.'
        ) from exc


def verify_payment_signature(order_id, payment_id, signature):
    message = f'{order_id}|{payment_id}'.encode()
    expected = hmac.new(
        settings.RAZORPAY_KEY_SECRET.encode(),
        message,
        hashlib.sha256,
    ).hexdigest()
    return hmac.compare_digest(expected, signature)


def generate_qr_code_base64(data):
    qr = qrcode.QRCode(version=1, box_size=8, border=2)
    qr.add_data(data)
    qr.make(fit=True)
    image = qr.make_image(fill_color='black', back_color='white')
    buffer = io.BytesIO()
    image.save(buffer, format='PNG')
    return base64.b64encode(buffer.getvalue()).decode()


def activate_subscription_post_payment(payment):
    from .models import MembershipCard

    subscription = payment.subscription
    if subscription:
        subscription.member.subscriptions.filter(status='active').exclude(
            id=subscription.id
        ).update(status='expired')
        subscription.status = 'active'
        subscription.save(update_fields=['status', 'updated_at'])

    qr_data = generate_qr_code_base64(str(payment.member_id))
    MembershipCard.objects.update_or_create(
        member=payment.member,
        defaults={'qr_code_url': f'data:image/png;base64,{qr_data}'},
    )
