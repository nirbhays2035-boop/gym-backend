import uuid
from django.db import models
from accounts.models import User


class Gym(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    pincode = models.CharField(max_length=10, blank=True)
    description = models.TextField(blank=True)
    logo_url = models.URLField(blank=True)
    website = models.URLField(blank=True)
    # Operating hours (stored as JSON: {"mon": "6:00-22:00", ...})
    operating_hours = models.JSONField(default=dict, blank=True)
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(
        User, on_delete=models.SET_NULL,
        null=True, related_name='gyms_created'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'gyms'
        ordering = ['-created_at']

    def __str__(self):
        return self.name


class Amenity(models.Model):
    ICON_CHOICES = [
        ('pool', 'Swimming Pool'),
        ('parking', 'Parking'),
        ('sauna', 'Sauna'),
        ('locker', 'Locker Room'),
        ('shower', 'Shower'),
        ('wifi', 'Wi-Fi'),
        ('cafe', 'Café / Juice Bar'),
        ('trainer', 'Personal Trainer'),
        ('cardio', 'Cardio Zone'),
        ('weights', 'Free Weights'),
        ('yoga', 'Yoga Studio'),
        ('sports', 'Sports Court'),
    ]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    gym = models.ForeignKey(Gym, on_delete=models.CASCADE, related_name='amenities')
    icon_slug = models.CharField(max_length=30, choices=ICON_CHOICES)
    label = models.CharField(max_length=100)

    class Meta:
        db_table = 'gym_amenities'
        unique_together = [['gym', 'icon_slug']]


class GymImage(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    gym = models.ForeignKey(Gym, on_delete=models.CASCADE, related_name='images')
    url = models.URLField()
    caption = models.CharField(max_length=200, blank=True)
    order = models.PositiveIntegerField(default=0)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'gym_images'
        ordering = ['order', 'uploaded_at']


class Staff(models.Model):
    DESIGNATION_CHOICES = [
        ('manager', 'Manager'),
        ('trainer', 'Trainer'),
        ('receptionist', 'Receptionist'),
        ('maintenance', 'Maintenance'),
        ('other', 'Other'),
    ]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='staff_profiles')
    gym = models.ForeignKey(Gym, on_delete=models.CASCADE, related_name='staff')
    designation = models.CharField(max_length=30, choices=DESIGNATION_CHOICES, default='other')
    joined_at = models.DateField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'gym_staff'
        unique_together = [['user', 'gym']]

    def __str__(self):
        return f'{self.user.full_name} @ {self.gym.name}'


class Announcement(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    gym = models.ForeignKey(Gym, on_delete=models.CASCADE, related_name='announcements')
    created_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, related_name='announcements_created'
    )
    title = models.CharField(max_length=200)
    body = models.TextField()
    is_pinned = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'announcements'
        ordering = ['-is_pinned', '-created_at']

    def __str__(self):
        return self.title
