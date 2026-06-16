from datetime import timedelta

from django.conf import settings
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from attendance.models import Attendance
from attendance.serializers import AttendanceSerializer
from core.permissions import IsAdmin, IsMember
from gyms.models import Gym, Staff
from members.models import Member, Subscription

from .models import MembershipCard, Payment
from .serializers import (
    CreateOrderSerializer,
    MembershipCardSerializer,
    PaymentSerializer,
    VerifyPaymentSerializer,
)
from .services import (
    activate_subscription_post_payment,
    create_razorpay_order,
    PaymentGatewayError,
    verify_payment_signature,
)


@api_view(['POST'])
@permission_classes([IsMember])
def create_order(request):
    serializer = CreateOrderSerializer(data=request.data, context={'request': request})
    serializer.is_valid(raise_exception=True)

    plan = serializer.context['plan']
    member = request.user.member_profile
    try:
        order = create_razorpay_order(plan.price)
    except PaymentGatewayError as exc:
        return Response(
            {'success': False, 'data': None, 'message': str(exc)},
            status=status.HTTP_502_BAD_GATEWAY,
        )

    today = timezone.localdate()
    with transaction.atomic():
        subscription = Subscription.objects.create(
            member=member,
            plan=plan,
            start_date=today,
            end_date=today + timedelta(days=plan.duration_days),
            status='pending',
        )
        payment = Payment.objects.create(
            member=member,
            subscription=subscription,
            amount=plan.price,
            currency=order.get('currency', 'INR'),
            razorpay_order_id=order['id'],
        )

    return Response({
        'success': True,
        'data': {
            'order_id': order['id'],
            'amount': order['amount'],
            'currency': order['currency'],
            'key_id': settings.RAZORPAY_KEY_ID,
            'payment_id': str(payment.id),
            'plan_name': plan.name,
            'member_name': member.user.full_name,
            'member_email': member.user.email,
            'member_phone': member.user.phone,
        },
        'message': 'Order created.',
    }, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([IsMember])
def verify_payment(request):
    serializer = VerifyPaymentSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    data = serializer.validated_data

    with transaction.atomic():
        payment = get_object_or_404(
            Payment.objects.select_for_update(),
            razorpay_order_id=data['razorpay_order_id'],
            member=request.user.member_profile,
        )
        if payment.status == 'captured':
            return Response({
                'success': True,
                'data': PaymentSerializer(payment).data,
                'message': 'Payment was already verified.',
            })

        if not verify_payment_signature(
            data['razorpay_order_id'],
            data['razorpay_payment_id'],
            data['razorpay_signature'],
        ):
            payment.status = 'failed'
            payment.save(update_fields=['status', 'updated_at'])
            return Response(
                {'success': False, 'data': None, 'message': 'Payment verification failed.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        payment.razorpay_payment_id = data['razorpay_payment_id']
        payment.razorpay_signature = data['razorpay_signature']
        payment.status = 'captured'
        payment.save(update_fields=[
            'razorpay_payment_id', 'razorpay_signature', 'status', 'updated_at',
        ])
        activate_subscription_post_payment(payment)

    return Response({
        'success': True,
        'data': PaymentSerializer(payment).data,
        'message': 'Payment verified. Subscription activated.',
    })


@api_view(['GET'])
@permission_classes([IsMember])
def my_payments(request):
    payments = request.user.member_profile.payments.select_related(
        'member__user', 'subscription__plan'
    )
    return Response({
        'success': True,
        'data': PaymentSerializer(payments, many=True).data,
        'message': 'OK',
    })


@api_view(['GET'])
@permission_classes([IsMember])
def my_membership_card(request):
    card = MembershipCard.objects.select_related(
        'member__user', 'member__gym'
    ).filter(member=request.user.member_profile).first()
    if not card:
        return Response(
            {'success': False, 'data': None, 'message': 'No membership card yet. Purchase a plan first.'},
            status=status.HTTP_404_NOT_FOUND,
        )
    return Response({
        'success': True,
        'data': MembershipCardSerializer(card).data,
        'message': 'OK',
    })


@api_view(['GET'])
@permission_classes([IsAdmin])
def all_payments(request):
    payments = Payment.objects.select_related('member__user', 'subscription__plan')
    if request.user.role == 'admin':
        gym_ids = Staff.objects.filter(
            user=request.user, is_active=True
        ).values_list('gym_id', flat=True)
        payments = payments.filter(member__gym_id__in=gym_ids)
    return Response({
        'success': True,
        'data': PaymentSerializer(payments, many=True).data,
        'message': 'OK',
    })


@api_view(['POST'])
@permission_classes([IsAdmin])
def qr_checkin(request):
    member_id = request.data.get('member_id')
    gym_id = request.data.get('gym_id')
    if not member_id or not gym_id:
        return Response(
            {'success': False, 'data': None, 'message': 'member_id and gym_id required.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    gym = get_object_or_404(Gym, id=gym_id, is_active=True)
    if request.user.role == 'admin' and not Staff.objects.filter(
        user=request.user, gym=gym, is_active=True
    ).exists():
        return Response(
            {'success': False, 'data': None, 'message': 'You do not manage this gym.'},
            status=status.HTTP_403_FORBIDDEN,
        )

    member = get_object_or_404(
        Member.objects.select_related('user'), id=member_id, gym=gym, is_active=True
    )
    if not member.active_subscription:
        return Response(
            {'success': False, 'data': None, 'message': 'Member has no active subscription.'},
            status=status.HTTP_403_FORBIDDEN,
        )

    log = Attendance.objects.create(member=member, gym=gym, logged_by='qr')
    return Response({
        'success': True,
        'data': {
            'member_name': member.user.full_name,
            'member_code': member.member_code,
            'check_in': log.check_in.isoformat(),
            'gym': gym.name,
        },
        'message': f'{member.user.full_name} checked in.',
    }, status=status.HTTP_201_CREATED)


@api_view(['GET'])
@permission_classes([IsMember])
def my_attendance(request):
    logs = request.user.member_profile.attendance_logs.select_related('gym')[:30]
    return Response({
        'success': True,
        'data': AttendanceSerializer(logs, many=True).data,
        'message': 'OK',
    })
