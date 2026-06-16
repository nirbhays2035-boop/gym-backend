import uuid

from django.db import models

from members.models import Member, Subscription


class Payment(models.Model):
    STATUS_CHOICES = [
        ('created', 'Order Created'),
        ('captured', 'Payment Captured'),
        ('failed', 'Payment Failed'),
        ('refunded', 'Refunded'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    member = models.ForeignKey(Member, on_delete=models.CASCADE, related_name='payments')
    subscription = models.OneToOneField(
        Subscription,
        on_delete=models.CASCADE,
        related_name='payment',
        null=True,
        blank=True,
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=10, default='INR')
    razorpay_order_id = models.CharField(max_length=100, unique=True)
    razorpay_payment_id = models.CharField(max_length=100, blank=True)
    razorpay_signature = models.CharField(max_length=255, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='created')
    invoice_number = models.CharField(max_length=30, unique=True, blank=True)
    invoice_url = models.URLField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'payments'
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.invoice_number:
            self.invoice_number = f'INV-{uuid.uuid4().hex[:12].upper()}'
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.invoice_number} - {self.member}'


class MembershipCard(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    member = models.OneToOneField(
        Member,
        on_delete=models.CASCADE,
        related_name='membership_card',
    )
    qr_code_url = models.TextField(blank=True)
    card_url = models.URLField(blank=True)
    generated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'membership_cards'

    def __str__(self):
        return f'Membership card - {self.member}'
