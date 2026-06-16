from django.utils.text import slugify
from rest_framework import serializers
from .models import Announcement, Gym, Amenity, GymImage, Staff
from accounts.models import User


class AmenitySerializer(serializers.ModelSerializer):
    class Meta:
        model = Amenity
        fields = ['id', 'icon_slug', 'label']
        read_only_fields = ['id']


class GymImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = GymImage
        fields = ['id', 'url', 'caption', 'order']
        read_only_fields = ['id']


class StaffUserSerializer(serializers.ModelSerializer):
    """Nested user info inside Staff."""
    class Meta:
        model = User
        fields = ['id', 'email', 'full_name', 'phone']


class StaffSerializer(serializers.ModelSerializer):
    user = StaffUserSerializer(read_only=True)

    class Meta:
        model = Staff
        fields = ['id', 'user', 'designation', 'joined_at', 'is_active', 'created_at']


class GymListSerializer(serializers.ModelSerializer):
    """Lightweight — for list views."""
    amenity_count = serializers.SerializerMethodField()
    image_count = serializers.SerializerMethodField()
    staff_count = serializers.SerializerMethodField()
    cover_image = serializers.SerializerMethodField()

    class Meta:
        model = Gym
        fields = [
            'id', 'name', 'slug', 'city', 'state', 'phone', 'email',
            'logo_url', 'cover_image', 'is_active',
            'amenity_count', 'image_count', 'staff_count', 'created_at',
        ]

    def get_amenity_count(self, obj):
        return obj.amenities.count()

    def get_image_count(self, obj):
        return obj.images.count()

    def get_staff_count(self, obj):
        return obj.staff.count()

    def get_cover_image(self, obj):
        first = obj.images.first()
        return first.url if first else None


class GymDetailSerializer(serializers.ModelSerializer):
    """Full detail — includes nested amenities, images."""
    amenities = AmenitySerializer(many=True, read_only=True)
    images = GymImageSerializer(many=True, read_only=True)
    staff_count = serializers.SerializerMethodField()

    class Meta:
        model = Gym
        fields = [
            'id', 'name', 'slug', 'email', 'phone', 'address', 'city',
            'state', 'pincode', 'description', 'logo_url', 'website',
            'operating_hours', 'is_active', 'amenities', 'images',
            'staff_count', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'slug', 'created_at', 'updated_at']

    def get_staff_count(self, obj):
        return obj.staff.filter(is_active=True).count()

    def validate_name(self, value):
        if not value.strip():
            raise serializers.ValidationError("Gym name cannot be blank.")
        return value.strip()

    def create(self, validated_data):
        name = validated_data['name']
        base_slug = slugify(name)
        slug, n = base_slug, 1
        while Gym.objects.filter(slug=slug).exists():
            slug = f'{base_slug}-{n}'
            n += 1
        validated_data['slug'] = slug
        validated_data['created_by'] = self.context['request'].user
        return super().create(validated_data)

    def update(self, instance, validated_data):
        if 'name' in validated_data and validated_data['name'] != instance.name:
            base_slug = slugify(validated_data['name'])
            slug, n = base_slug, 1
            while Gym.objects.filter(slug=slug).exclude(pk=instance.pk).exists():
                slug = f'{base_slug}-{n}'
                n += 1
            validated_data['slug'] = slug
        return super().update(instance, validated_data)


class AddStaffSerializer(serializers.Serializer):
    email = serializers.EmailField()
    designation = serializers.ChoiceField(choices=Staff.DESIGNATION_CHOICES)

    def validate_email(self, value):
        try:
            user = User.objects.get(email=value)
        except User.DoesNotExist:
            raise serializers.ValidationError("No user found with this email.")
        if user.role not in ('admin', 'super_admin'):
            raise serializers.ValidationError(
                "User must have admin role to be added as staff. "
                "Update their role first."
            )
        self.context['staff_user'] = user
        return value

    def save(self, gym):
        user = self.context['staff_user']
        staff, created = Staff.objects.get_or_create(
            user=user, gym=gym,
            defaults={'designation': self.validated_data['designation']}
        )
        if not created:
            staff.designation = self.validated_data['designation']
            staff.is_active = True
            staff.save()
        return staff


class BulkAmenitySerializer(serializers.Serializer):
    """Replace gym's amenity list in one shot."""
    amenities = AmenitySerializer(many=True)

    def save(self, gym):
        gym.amenities.all().delete()
        Amenity.objects.bulk_create([
            Amenity(
                gym=gym,
                icon_slug=item['icon_slug'],
                label=item['label'],
            )
            for item in self.validated_data['amenities']
        ])
        return gym.amenities.all()


class AnnouncementSerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source='created_by.full_name', read_only=True)
    gym_name = serializers.CharField(source='gym.name', read_only=True)

    class Meta:
        model = Announcement
        fields = [
            'id', 'gym', 'gym_name', 'created_by_name', 'title', 'body',
            'is_pinned', 'created_at',
        ]
        read_only_fields = ['id', 'created_at']
