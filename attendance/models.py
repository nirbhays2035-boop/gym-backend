import uuid

from django.db import models

from gyms.models import Gym
from members.models import Member


class Attendance(models.Model):
    LOGGED_BY_CHOICES = [('qr', 'QR Scan'), ('manual', 'Manual')]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    member = models.ForeignKey(Member, on_delete=models.CASCADE, related_name='attendance_logs')
    gym = models.ForeignKey(Gym, on_delete=models.CASCADE, related_name='attendance_logs')
    check_in = models.DateTimeField(auto_now_add=True)
    check_out = models.DateTimeField(null=True, blank=True)
    logged_by = models.CharField(max_length=20, choices=LOGGED_BY_CHOICES, default='manual')

    class Meta:
        db_table = 'attendance'
        ordering = ['-check_in']

    def __str__(self):
        return f'{self.member} - {self.check_in.date()}'

    @property
    def duration_minutes(self):
        if self.check_out:
            return int((self.check_out - self.check_in).total_seconds() / 60)
        return None
