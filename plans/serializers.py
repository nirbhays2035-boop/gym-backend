from rest_framework import serializers
from .models import MembershipPlan


class MembershipPlanSerializer(serializers.ModelSerializer):
    gym_name      = serializers.CharField(source='gym.name', read_only=True)
    duration_label = serializers.CharField(source='get_duration_days_display', read_only=True)
    subscriber_count = serializers.SerializerMethodField()

    class Meta:
        model  = MembershipPlan
        fields = [
            'id', 'gym', 'gym_name', 'name', 'description',
            'price', 'duration_days', 'duration_label',
            'features', 'is_active', 'is_featured',
            'subscriber_count', 'created_at',
        ]
        read_only_fields = ['id', 'created_at']

    def get_subscriber_count(self, obj):
        return obj.subscriptions.filter(status='active').count()

    def validate_price(self, value):
        if value <= 0:
            raise serializers.ValidationError("Price must be greater than 0.")
        return value

    def validate_features(self, value):
        if not isinstance(value, list):
            raise serializers.ValidationError("Features must be a list of strings.")
        return [str(f).strip() for f in value if str(f).strip()]
