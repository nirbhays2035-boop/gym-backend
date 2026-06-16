from rest_framework import serializers
from django.utils import timezone
from datetime import timedelta
from .models import Member, Subscription
from accounts.models import User
from plans.models import MembershipPlan
from plans.serializers import MembershipPlanSerializer


class MemberUserSerializer(serializers.ModelSerializer):
    class Meta:
        model  = User
        fields = ['id', 'email', 'full_name', 'phone', 'is_active']


class SubscriptionSerializer(serializers.ModelSerializer):
    plan        = MembershipPlanSerializer(read_only=True)
    plan_id     = serializers.PrimaryKeyRelatedField(
        queryset=MembershipPlan.objects.all(), source='plan', write_only=True
    )
    days_remaining = serializers.IntegerField(read_only=True)
    is_expiring_soon = serializers.SerializerMethodField()

    class Meta:
        model  = Subscription
        fields = [
            'id', 'plan', 'plan_id', 'start_date', 'end_date',
            'status', 'days_remaining', 'is_expiring_soon', 'created_at',
        ]
        read_only_fields = ['id', 'start_date', 'end_date', 'status', 'created_at']

    def get_is_expiring_soon(self, obj):
        return obj.status == 'active' and obj.days_remaining <= 7


class MemberListSerializer(serializers.ModelSerializer):
    """Lightweight for list views."""
    user              = MemberUserSerializer(read_only=True)
    gym_name          = serializers.CharField(source='gym.name', read_only=True)
    active_plan_name  = serializers.SerializerMethodField()
    subscription_status = serializers.SerializerMethodField()

    class Meta:
        model  = Member
        fields = [
            'id', 'user', 'gym_name', 'member_code',
            'profile_pic_url', 'is_active',
            'active_plan_name', 'subscription_status', 'joined_at',
        ]

    def get_active_plan_name(self, obj):
        sub = obj.active_subscription
        return sub.plan.name if sub else None

    def get_subscription_status(self, obj):
        sub = obj.active_subscription
        if not sub:
            return 'no_plan'
        if sub.days_remaining <= 7:
            return 'expiring_soon'
        return 'active'


class MemberDetailSerializer(serializers.ModelSerializer):
    user          = MemberUserSerializer(read_only=True)
    gym_name      = serializers.CharField(source='gym.name', read_only=True)
    subscriptions = SubscriptionSerializer(many=True, read_only=True)
    active_subscription = SubscriptionSerializer(read_only=True)

    class Meta:
        model  = Member
        fields = [
            'id', 'user', 'gym', 'gym_name', 'member_code',
            'date_of_birth', 'gender', 'address',
            'emergency_contact_name', 'emergency_contact_phone',
            'profile_pic_url', 'notes', 'is_active',
            'subscriptions', 'active_subscription', 'joined_at', 'updated_at',
        ]
        read_only_fields = ['id', 'member_code', 'joined_at', 'updated_at']


class CreateMemberSerializer(serializers.Serializer):
    """Admin creates member: creates User + Member profile together."""
    full_name   = serializers.CharField(max_length=150)
    email       = serializers.EmailField()
    phone       = serializers.CharField(max_length=20, required=False, allow_blank=True)
    password    = serializers.CharField(write_only=True, min_length=8, default='GymOS@1234')
    gym         = serializers.PrimaryKeyRelatedField(
        queryset=__import__('gyms.models', fromlist=['Gym']).Gym.objects.all()
    )
    date_of_birth = serializers.DateField(required=False, allow_null=True)
    gender        = serializers.ChoiceField(choices=Member.GENDER_CHOICES, required=False, allow_blank=True)
    address       = serializers.CharField(required=False, allow_blank=True)
    notes         = serializers.CharField(required=False, allow_blank=True)

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        return value

    def create(self, validated_data):
        gym   = validated_data.pop('gym')
        password = validated_data.pop('password', 'GymOS@1234')
        member_fields = {
            k: validated_data.pop(k)
            for k in ['date_of_birth', 'gender', 'address', 'notes']
            if k in validated_data
        }
        user = User.objects.create_user(
            email=validated_data['email'],
            full_name=validated_data['full_name'],
            phone=validated_data.get('phone', ''),
            password=password,
            role='member',
        )
        member = Member.objects.create(user=user, gym=gym, **member_fields)
        return member


class AssignPlanSerializer(serializers.Serializer):
    plan_id = serializers.UUIDField()

    def validate_plan_id(self, value):
        try:
            plan = MembershipPlan.objects.get(id=value, is_active=True)
        except MembershipPlan.DoesNotExist:
            raise serializers.ValidationError("Plan not found or inactive.")
        self.context['plan'] = plan
        return value

    def save(self, member):
        plan  = self.context['plan']
        today = timezone.now().date()
        # Expire any current active subscription
        member.subscriptions.filter(status='active').update(status='expired')
        return Subscription.objects.create(
            member=member,
            plan=plan,
            start_date=today,
            end_date=today + timedelta(days=plan.duration_days),
            status='active',
        )
