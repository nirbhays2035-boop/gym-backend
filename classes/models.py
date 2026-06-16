import uuid

from django.db import models
from django.utils import timezone

from accounts.models import User
from gyms.models import Gym
from members.models import Member


class GymClass(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    gym = models.ForeignKey(Gym, on_delete=models.CASCADE, related_name='classes')
    title = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    trainer = models.CharField(max_length=100, blank=True)
    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField()
    capacity = models.PositiveIntegerField(default=20)
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, related_name='classes_created'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'gym_classes'
        ordering = ['starts_at']

    def __str__(self):
        return f'{self.title} @ {self.gym.name}'

    @property
    def bookings_count(self):
        return self.bookings.filter(status='confirmed').count()

    @property
    def spots_remaining(self):
        return max(0, self.capacity - self.bookings_count)

    @property
    def is_full(self):
        return self.spots_remaining == 0

    @property
    def is_past(self):
        return self.ends_at < timezone.now()


class ClassBooking(models.Model):
    STATUS_CHOICES = [
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
        ('waitlisted', 'Waitlisted'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    gym_class = models.ForeignKey(GymClass, on_delete=models.CASCADE, related_name='bookings')
    member = models.ForeignKey(Member, on_delete=models.CASCADE, related_name='class_bookings')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='confirmed')
    booked_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'class_bookings'
        unique_together = [['gym_class', 'member']]
        ordering = ['-booked_at']

    def __str__(self):
        return f'{self.member} -> {self.gym_class.title}'
