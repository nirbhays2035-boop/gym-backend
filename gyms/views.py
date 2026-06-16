from rest_framework import generics, status, filters
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.shortcuts import get_object_or_404

from core.permissions import IsSuperAdmin, IsAdmin, IsMember
from .models import Announcement, Gym, Staff, GymImage
from .serializers import (
    GymListSerializer, GymDetailSerializer,
    StaffSerializer, AddStaffSerializer,
    AnnouncementSerializer, BulkAmenitySerializer, GymImageSerializer, AmenitySerializer,
)


class GymListCreateView(generics.ListCreateAPIView):
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'city', 'state', 'email']
    ordering_fields = ['name', 'created_at']
    ordering = ['-created_at']

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsSuperAdmin()]
        return [IsAdmin()]

    def get_serializer_class(self):
        return GymDetailSerializer if self.request.method == 'POST' else GymListSerializer

    def get_queryset(self):
        qs = Gym.objects.prefetch_related('amenities', 'images', 'staff')
        if self.request.user.role == 'admin':
            gym_ids = Staff.objects.filter(
                user=self.request.user, is_active=True
            ).values_list('gym_id', flat=True)
            return qs.filter(id__in=gym_ids)
        return qs

    def list(self, request, *args, **kwargs):
        qs = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(qs)
        data = GymListSerializer(page or qs, many=True).data
        if page is not None:
            return self.get_paginated_response(data)
        return Response({'success': True, 'data': data, 'message': 'OK'})

    def create(self, request, *args, **kwargs):
        serializer = GymDetailSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        gym = serializer.save()
        return Response(
            {'success': True, 'data': GymDetailSerializer(gym).data, 'message': 'Gym created.'},
            status=status.HTTP_201_CREATED
        )


class GymDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = GymDetailSerializer
    lookup_field = 'id'

    def get_queryset(self):
        qs = Gym.objects.prefetch_related('amenities', 'images', 'staff__user')
        if self.request.user.role == 'admin':
            gym_ids = Staff.objects.filter(
                user=self.request.user, is_active=True
            ).values_list('gym_id', flat=True)
            return qs.filter(id__in=gym_ids)
        return qs

    def get_permissions(self):
        if self.request.method in ('PUT', 'PATCH', 'DELETE'):
            return [IsSuperAdmin()]
        return [IsAdmin()]

    def retrieve(self, request, *args, **kwargs):
        gym = self.get_object()
        return Response({'success': True, 'data': GymDetailSerializer(gym).data, 'message': 'OK'})

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        gym = self.get_object()
        serializer = GymDetailSerializer(
            gym, data=request.data, partial=partial, context={'request': request}
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({'success': True, 'data': serializer.data, 'message': 'Gym updated.'})

    def destroy(self, request, *args, **kwargs):
        gym = self.get_object()
        gym.is_active = False
        gym.save()
        return Response({'success': True, 'data': None, 'message': 'Gym deactivated.'})


class GymStaffListView(generics.ListAPIView):
    serializer_class = StaffSerializer
    permission_classes = [IsAdmin]

    def get_queryset(self):
        gym = get_object_or_404(Gym, id=self.kwargs['gym_id'])
        return Staff.objects.filter(gym=gym).select_related('user')

    def list(self, request, *args, **kwargs):
        data = StaffSerializer(self.get_queryset(), many=True).data
        return Response({'success': True, 'data': data, 'message': 'OK'})


@api_view(['POST'])
@permission_classes([IsSuperAdmin])
def add_staff(request, gym_id):
    gym = get_object_or_404(Gym, id=gym_id)
    serializer = AddStaffSerializer(data=request.data, context={'request': request})
    serializer.is_valid(raise_exception=True)
    staff = serializer.save(gym=gym)
    return Response(
        {'success': True, 'data': StaffSerializer(staff).data, 'message': 'Staff added.'},
        status=status.HTTP_201_CREATED
    )


@api_view(['PATCH'])
@permission_classes([IsSuperAdmin])
def remove_staff(request, gym_id, staff_id):
    staff = get_object_or_404(Staff, id=staff_id, gym__id=gym_id)
    staff.is_active = False
    staff.save()
    return Response({'success': True, 'data': None, 'message': 'Staff removed.'})


@api_view(['GET', 'PUT'])
@permission_classes([IsAdmin])
def gym_amenities(request, gym_id):
    gym = get_object_or_404(Gym, id=gym_id)
    if request.method == 'GET':
        return Response({
            'success': True,
            'data': AmenitySerializer(gym.amenities.all(), many=True).data,
            'message': 'OK',
        })
    serializer = BulkAmenitySerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    amenities = serializer.save(gym=gym)
    return Response({
        'success': True,
        'data': AmenitySerializer(amenities, many=True).data,
        'message': 'Amenities updated.',
    })


@api_view(['POST'])
@permission_classes([IsAdmin])
def add_gym_image(request, gym_id):
    gym = get_object_or_404(Gym, id=gym_id)
    serializer = GymImageSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    image = serializer.save(gym=gym)
    return Response(
        {'success': True, 'data': GymImageSerializer(image).data, 'message': 'Image added.'},
        status=status.HTTP_201_CREATED
    )


@api_view(['DELETE'])
@permission_classes([IsAdmin])
def delete_gym_image(request, gym_id, image_id):
    image = get_object_or_404(GymImage, id=image_id, gym__id=gym_id)
    image.delete()
    return Response({'success': True, 'data': None, 'message': 'Image removed.'})


class AnnouncementListCreateView(generics.ListCreateAPIView):
    serializer_class = AnnouncementSerializer
    permission_classes = [IsAdmin]

    def get_queryset(self):
        qs = Announcement.objects.select_related('gym', 'created_by')
        if self.request.user.role == 'admin':
            gym_ids = Staff.objects.filter(
                user=self.request.user, is_active=True
            ).values_list('gym_id', flat=True)
            qs = qs.filter(gym_id__in=gym_ids)
        gym_id = self.request.query_params.get('gym')
        if gym_id:
            qs = qs.filter(gym_id=gym_id)
        return qs

    def list(self, request, *args, **kwargs):
        data = self.get_serializer(self.get_queryset(), many=True).data
        return Response({'success': True, 'data': data, 'message': 'OK'})

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        gym = serializer.validated_data['gym']
        if request.user.role == 'admin' and not Staff.objects.filter(
            user=request.user, gym=gym, is_active=True
        ).exists():
            return Response({'success': False, 'message': 'Not allowed.'}, status=403)
        announcement = serializer.save(created_by=request.user)
        return Response(
            {'success': True, 'data': self.get_serializer(announcement).data,
             'message': 'Announcement posted.'},
            status=status.HTTP_201_CREATED,
        )


class AnnouncementDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = AnnouncementSerializer
    lookup_field = 'id'
    permission_classes = [IsAdmin]

    def get_queryset(self):
        qs = Announcement.objects.select_related('gym', 'created_by')
        if self.request.user.role == 'admin':
            gym_ids = Staff.objects.filter(
                user=self.request.user, is_active=True
            ).values_list('gym_id', flat=True)
            qs = qs.filter(gym_id__in=gym_ids)
        return qs

    def retrieve(self, request, *args, **kwargs):
        return Response({'success': True, 'data': self.get_serializer(self.get_object()).data,
                         'message': 'OK'})

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        serializer = self.get_serializer(self.get_object(), data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        if 'gym' in serializer.validated_data and request.user.role == 'admin':
            if not Staff.objects.filter(
                user=request.user, gym=serializer.validated_data['gym'], is_active=True
            ).exists():
                return Response({'success': False, 'message': 'Not allowed.'}, status=403)
        serializer.save()
        return Response({'success': True, 'data': serializer.data, 'message': 'Updated.'})

    def destroy(self, request, *args, **kwargs):
        self.get_object().delete()
        return Response({'success': True, 'data': None, 'message': 'Deleted.'})


@api_view(['GET'])
@permission_classes([IsMember])
def member_announcements(request):
    gym = request.user.member_profile.gym
    if gym is None:
        return Response({'success': False, 'message': 'Member gym not found.'}, status=404)
    qs = Announcement.objects.filter(gym=gym).select_related('gym', 'created_by')
    return Response({'success': True,
                     'data': AnnouncementSerializer(qs, many=True).data,
                     'message': 'OK'})
