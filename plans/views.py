from rest_framework import generics, filters, status
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from core.permissions import IsAdmin
from rest_framework.permissions import IsAuthenticated
from .models import MembershipPlan
from .serializers import MembershipPlanSerializer
from gyms.models import Gym


class PlanListCreateView(generics.ListCreateAPIView):
    serializer_class = MembershipPlanSerializer
    filter_backends  = [filters.SearchFilter, filters.OrderingFilter]
    search_fields    = ['name', 'gym__name']
    ordering_fields  = ['price', 'created_at']

    def get_permissions(self):
        if self.request.method == 'GET':
            return [IsAuthenticated()]
        return [IsAdmin()]

    def get_queryset(self):
        qs = MembershipPlan.objects.select_related('gym')
        gym_id = self.request.query_params.get('gym')
        if gym_id:
            qs = qs.filter(gym__id=gym_id)
        if self.request.user.role == 'member':
            qs = qs.filter(gym=self.request.user.member_profile.gym, is_active=True)
        elif self.request.user.role == 'admin':
            from gyms.models import Staff
            gym_ids = Staff.objects.filter(
                user=self.request.user, is_active=True
            ).values_list('gym_id', flat=True)
            qs = qs.filter(gym__id__in=gym_ids)
        return qs

    def list(self, request, *args, **kwargs):
        qs   = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(qs)
        data = MembershipPlanSerializer(page or qs, many=True).data
        if page:
            return self.get_paginated_response(data)
        return Response({'success': True, 'data': data, 'message': 'OK'})

    def create(self, request, *args, **kwargs):
        serializer = MembershipPlanSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        plan = serializer.save()
        return Response(
            {'success': True, 'data': MembershipPlanSerializer(plan).data, 'message': 'Plan created.'},
            status=status.HTTP_201_CREATED
        )


class PlanDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset         = MembershipPlan.objects.select_related('gym')
    serializer_class = MembershipPlanSerializer
    lookup_field     = 'id'
    permission_classes = [IsAdmin]

    def retrieve(self, request, *args, **kwargs):
        return Response({'success': True, 'data': self.get_serializer(self.get_object()).data, 'message': 'OK'})

    def update(self, request, *args, **kwargs):
        partial    = kwargs.pop('partial', False)
        serializer = self.get_serializer(self.get_object(), data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({'success': True, 'data': serializer.data, 'message': 'Plan updated.'})

    def destroy(self, request, *args, **kwargs):
        plan = self.get_object()
        plan.is_active = False
        plan.save()
        return Response({'success': True, 'data': None, 'message': 'Plan deactivated.'})
