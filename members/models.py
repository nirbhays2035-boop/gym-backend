import uuid
from django.db import models
from django.utils import timezone
from accounts.models import User
from gyms.models import Gym
from plans.models import MembershipPlan


class Member(models.Model):
    GENDER_CHOICES = [('M', 'Male'), ('F', 'Female'), ('O', 'Other'), ('N', 'Prefer not to say')]

    id              = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user            = models.OneToOneField(User, on_delete=models.CASCADE, related_name='member_profile')
    gym             = models.ForeignKey(Gym, on_delete=models.SET_NULL, null=True, related_name='members')
    member_code     = models.CharField(max_length=20, unique=True, blank=True)
    date_of_birth   = models.DateField(null=True, blank=True)
    gender          = models.CharField(max_length=1, choices=GENDER_CHOICES, blank=True)
    address         = models.TextField(blank=True)
    emergency_contact_name  = models.CharField(max_length=100, blank=True)
    emergency_contact_phone = models.CharField(max_length=20, blank=True)
    profile_pic_url = models.URLField(blank=True)
    notes           = models.TextField(blank=True)  # Admin notes
    is_active       = models.BooleanField(default=True)
    joined_at       = models.DateTimeField(auto_now_add=True)
    updated_at      = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'members'
        ordering = ['-joined_at']

    def __str__(self):
        return f'{self.user.full_name} ({self.member_code})'

    def save(self, *args, **kwargs):
        if not self.member_code:
            # GYM-XXXX format
            last = Member.objects.filter(
                gym=self.gym
            ).exclude(member_code='').order_by('-joined_at').first()
            if last and last.member_code:
                try:
                    num = int(last.member_code.split('-')[-1]) + 1
                except ValueError:
                    num = 1
            else:
                num = 1
            prefix = (self.gym.name[:3].upper() if self.gym else 'GYM')
            self.member_code = f'{prefix}-{num:04d}'
        super().save(*args, **kwargs)

    @property
    def active_subscription(self):
        return self.subscriptions.filter(
            status='active',
            end_date__gte=timezone.now().date()
        ).select_related('plan').first()


class Subscription(models.Model):
    STATUS_CHOICES = [
        ('active',   'Active'),
        ('expired',  'Expired'),
        ('cancelled','Cancelled'),
        ('pending',  'Pending Payment'),
    ]
    id         = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    member     = models.ForeignKey(Member, on_delete=models.CASCADE, related_name='subscriptions')
    plan       = models.ForeignKey(MembershipPlan, on_delete=models.PROTECT, related_name='subscriptions')
    start_date = models.DateField()
    end_date   = models.DateField()
    status     = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'subscriptions'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.member} — {self.plan.name} ({self.status})'

    @property
    def days_remaining(self):
        if self.status != 'active':
            return 0
        delta = self.end_date - timezone.now().date()
        return max(0, delta.days)
