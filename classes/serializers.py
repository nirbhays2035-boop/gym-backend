from rest_framework import serializers

from .models import ClassBooking, GymClass


class GymClassSerializer(serializers.ModelSerializer):
    bookings_count = serializers.IntegerField(read_only=True)
    spots_remaining = serializers.IntegerField(read_only=True)
    is_full = serializers.BooleanField(read_only=True)
    is_past = serializers.BooleanField(read_only=True)
    member_booked = serializers.SerializerMethodField()

    class Meta:
        model = GymClass
        fields = [
            'id', 'gym', 'title', 'description', 'trainer', 'starts_at',
            'ends_at', 'capacity', 'bookings_count', 'spots_remaining',
            'is_full', 'is_past', 'member_booked', 'is_active', 'created_at',
        ]
        read_only_fields = ['id', 'created_at']

    def get_member_booked(self, obj):
        request = self.context.get('request')
        if not request or not hasattr(request.user, 'member_profile'):
            return False
        return obj.bookings.filter(
            member=request.user.member_profile,
            status='confirmed',
        ).exists()

    def validate(self, attrs):
        starts_at = attrs.get('starts_at', getattr(self.instance, 'starts_at', None))
        ends_at = attrs.get('ends_at', getattr(self.instance, 'ends_at', None))
        if starts_at and ends_at and ends_at <= starts_at:
            raise serializers.ValidationError('End time must be after start time.')
        return attrs


class ClassBookingSerializer(serializers.ModelSerializer):
    class_title = serializers.CharField(source='gym_class.title', read_only=True)
    class_starts = serializers.DateTimeField(source='gym_class.starts_at', read_only=True)
    class_ends = serializers.DateTimeField(source='gym_class.ends_at', read_only=True)
    trainer = serializers.CharField(source='gym_class.trainer', read_only=True)
    gym_name = serializers.CharField(source='gym_class.gym.name', read_only=True)
    member_name = serializers.CharField(source='member.user.full_name', read_only=True)

    class Meta:
        model = ClassBooking
        fields = [
            'id', 'gym_class', 'class_title', 'class_starts', 'class_ends',
            'trainer', 'gym_name', 'member', 'member_name', 'status', 'booked_at',
        ]
        read_only_fields = ['id', 'booked_at', 'member']
