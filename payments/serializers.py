from rest_framework import serializers

from plans.models import MembershipPlan

from .models import MembershipCard, Payment


class PaymentSerializer(serializers.ModelSerializer):
    plan_name = serializers.CharField(source='subscription.plan.name', read_only=True)
    member_name = serializers.CharField(source='member.user.full_name', read_only=True)

    class Meta:
        model = Payment
        fields = [
            'id', 'member', 'member_name', 'subscription', 'plan_name',
            'amount', 'currency', 'razorpay_order_id', 'razorpay_payment_id',
            'status', 'invoice_number', 'invoice_url', 'created_at',
        ]
        read_only_fields = fields


class CreateOrderSerializer(serializers.Serializer):
    plan_id = serializers.UUIDField()

    def validate_plan_id(self, value):
        try:
            plan = MembershipPlan.objects.select_related('gym').get(id=value, is_active=True)
        except MembershipPlan.DoesNotExist as exc:
            raise serializers.ValidationError('Plan not found or inactive.') from exc

        member = self.context['request'].user.member_profile
        if plan.gym_id != member.gym_id:
            raise serializers.ValidationError('This plan does not belong to your gym.')
        self.context['plan'] = plan
        return value


class VerifyPaymentSerializer(serializers.Serializer):
    razorpay_order_id = serializers.CharField()
    razorpay_payment_id = serializers.CharField()
    razorpay_signature = serializers.CharField()


class MembershipCardSerializer(serializers.ModelSerializer):
    member_name = serializers.CharField(source='member.user.full_name', read_only=True)
    member_code = serializers.CharField(source='member.member_code', read_only=True)
    gym_name = serializers.CharField(source='member.gym.name', read_only=True)
    plan_name = serializers.SerializerMethodField()

    class Meta:
        model = MembershipCard
        fields = [
            'id', 'member_name', 'member_code', 'gym_name', 'plan_name',
            'qr_code_url', 'card_url', 'generated_at',
        ]

    def get_plan_name(self, obj):
        subscription = obj.member.active_subscription
        return subscription.plan.name if subscription else None
