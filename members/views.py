from rest_framework import generics, filters, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from core.permissions import IsAdmin, IsMember
from .models import Member, Subscription
from .serializers import (
    MemberListSerializer, MemberDetailSerializer,
    CreateMemberSerializer, SubscriptionSerializer,
    AssignPlanSerializer,
)


class MemberListCreateView(generics.ListCreateAPIView):
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields   = ['user__full_name', 'user__email', 'member_code']
    ordering_fields = ['joined_at', 'user__full_name']
    ordering        = ['-joined_at']

    def get_permissions(self):
        return [IsAdmin()]

    def get_queryset(self):
        qs = Member.objects.select_related('user', 'gym').prefetch_related('subscriptions__plan')
        if self.request.user.role == 'admin':
            from gyms.models import Staff
            gym_ids = Staff.objects.filter(
                user=self.request.user, is_active=True
            ).values_list('gym_id', flat=True)
            qs = qs.filter(gym__id__in=gym_ids)
        # Optional filters
        gym_id = self.request.query_params.get('gym')
        if gym_id:
            qs = qs.filter(gym__id=gym_id)
        sub_status = self.request.query_params.get('subscription_status')
        if sub_status == 'active':
            from django.utils import timezone
            qs = qs.filter(subscriptions__status='active', subscriptions__end_date__gte=timezone.now().date())
        elif sub_status == 'no_plan':
            qs = qs.exclude(subscriptions__status='active')
        return qs.distinct()

    def list(self, request, *args, **kwargs):
        qs   = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(qs)
        data = MemberListSerializer(page or qs, many=True).data
        if page:
            return self.get_paginated_response(data)
        return Response({'success': True, 'data': data, 'message': 'OK'})

    def create(self, request, *args, **kwargs):
        serializer = CreateMemberSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        member = serializer.save()
        return Response(
            {'success': True, 'data': MemberDetailSerializer(member).data, 'message': 'Member created.'},
            status=status.HTTP_201_CREATED
        )


class MemberDetailView(generics.RetrieveUpdateDestroyAPIView):
    lookup_field = 'id'

    def get_permissions(self):
        return [IsAdmin()]

    def get_queryset(self):
        return Member.objects.select_related('user', 'gym').prefetch_related('subscriptions__plan')

    def retrieve(self, request, *args, **kwargs):
        return Response({'success': True, 'data': MemberDetailSerializer(self.get_object()).data, 'message': 'OK'})

    def update(self, request, *args, **kwargs):
        partial    = kwargs.pop('partial', False)
        serializer = MemberDetailSerializer(self.get_object(), data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({'success': True, 'data': serializer.data, 'message': 'Member updated.'})

    def destroy(self, request, *args, **kwargs):
        member = self.get_object()
        member.is_active = False
        member.user.is_active = False
        member.user.save()
        member.save()
        return Response({'success': True, 'data': None, 'message': 'Member deactivated.'})


@api_view(['POST'])
@permission_classes([IsAdmin])
def assign_plan(request, member_id):
    member     = get_object_or_404(Member, id=member_id)
    serializer = AssignPlanSerializer(data=request.data, context={'request': request})
    serializer.is_valid(raise_exception=True)
    sub = serializer.save(member=member)
    return Response(
        {'success': True, 'data': SubscriptionSerializer(sub).data, 'message': 'Plan assigned.'},
        status=status.HTTP_201_CREATED
    )


@api_view(['GET'])
@permission_classes([IsAdmin])
def member_subscriptions(request, member_id):
    member = get_object_or_404(Member, id=member_id)
    subs   = member.subscriptions.select_related('plan').order_by('-created_at')
    return Response({'success': True, 'data': SubscriptionSerializer(subs, many=True).data, 'message': 'OK'})


# ── Member self-service ──────────────────────────────────────────

@api_view(['GET'])
@permission_classes([IsMember])
def my_profile(request):
    try:
        member = request.user.member_profile
    except Member.DoesNotExist:
        return Response({'success': False, 'message': 'Member profile not found.'}, status=404)
    return Response({'success': True, 'data': MemberDetailSerializer(member).data, 'message': 'OK'})
