import uuid
from django.db import models
from gyms.models import Gym


class MembershipPlan(models.Model):
    DURATION_CHOICES = [
        (30,  '1 Month'),
        (60,  '2 Months'),
        (90,  '3 Months'),
        (180, '6 Months'),
        (365, '1 Year'),
    ]
    id           = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    gym          = models.ForeignKey(Gym, on_delete=models.CASCADE, related_name='plans')
    name         = models.CharField(max_length=150)
    description  = models.TextField(blank=True)
    price        = models.DecimalField(max_digits=10, decimal_places=2)
    duration_days = models.PositiveIntegerField(choices=DURATION_CHOICES)
    features     = models.JSONField(default=list, blank=True)  # ["Cardio access", "Locker", ...]
    is_active    = models.BooleanField(default=True)
    is_featured  = models.BooleanField(default=False)
    created_at   = models.DateTimeField(auto_now_add=True)
    updated_at   = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'membership_plans'
        ordering = ['price']

    def __str__(self):
        return f'{self.name} — {self.gym.name}'
