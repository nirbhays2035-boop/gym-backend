from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import filters, generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from core.permissions import IsAdmin, IsMember
from gyms.models import Staff
from .models import ClassBooking, GymClass
from .serializers import ClassBookingSerializer, GymClassSerializer


def _admin_gym_ids(user):
    return Staff.objects.filter(user=user, is_active=True).values_list('gym_id', flat=True)


class GymClassListCreateView(generics.ListCreateAPIView):
    serializer_class = GymClassSerializer
    permission_classes = [IsAdmin]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['title', 'trainer']
    ordering_fields = ['starts_at']
    ordering = ['starts_at']

    def get_queryset(self):
        qs = GymClass.objects.select_related('gym')
        if self.request.user.role == 'admin':
            qs = qs.filter(gym_id__in=_admin_gym_ids(self.request.user))
        gym_id = self.request.query_params.get('gym')
        if gym_id:
            qs = qs.filter(gym_id=gym_id)
        if self.request.query_params.get('upcoming'):
            qs = qs.filter(starts_at__gte=timezone.now())
        return qs.filter(is_active=True)

    def list(self, request, *args, **kwargs):
        qs = self.filter_queryset(self.get_queryset())
        data = self.get_serializer(qs, many=True).data
        return Response({'success': True, 'data': data, 'message': 'OK'})

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        gym = serializer.validated_data['gym']
        if request.user.role == 'admin' and not Staff.objects.filter(
            user=request.user, gym=gym, is_active=True
        ).exists():
            return Response({'success': False, 'message': 'Not allowed.'}, status=403)
        gym_class = serializer.save(created_by=request.user)
        return Response(
            {'success': True, 'data': self.get_serializer(gym_class).data,
             'message': 'Class created.'},
            status=status.HTTP_201_CREATED,
        )


class GymClassDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = GymClassSerializer
    lookup_field = 'id'
    permission_classes = [IsAdmin]

    def get_queryset(self):
        qs = GymClass.objects.select_related('gym')
        if self.request.user.role == 'admin':
            qs = qs.filter(gym_id__in=_admin_gym_ids(self.request.user))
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
        return Response({'success': True, 'data': serializer.data, 'message': 'Class updated.'})

    def destroy(self, request, *args, **kwargs):
        obj = self.get_object()
        obj.is_active = False
        obj.save(update_fields=['is_active'])
        return Response({'success': True, 'data': None, 'message': 'Class cancelled.'})


@api_view(['GET'])
@permission_classes([IsMember])
def member_classes(request):
    member = request.user.member_profile
    qs = GymClass.objects.filter(
        gym=member.gym, is_active=True, starts_at__gte=timezone.now()
    ).order_by('starts_at')
    data = GymClassSerializer(qs, many=True, context={'request': request}).data
    return Response({'success': True, 'data': data, 'message': 'OK'})


@api_view(['POST'])
@permission_classes([IsMember])
def book_class(request, class_id):
    member = request.user.member_profile
    gym_class = get_object_or_404(
        GymClass, id=class_id, gym=member.gym, is_active=True
    )
    if not member.active_subscription:
        return Response({'success': False,
                         'message': 'Active subscription required to book a class.'}, status=403)
    if gym_class.is_past:
        return Response({'success': False, 'message': 'This class has already ended.'}, status=400)
    if gym_class.is_full:
        return Response({'success': False, 'message': 'This class is full.'}, status=400)

    booking, created = ClassBooking.objects.get_or_create(
        gym_class=gym_class, member=member, defaults={'status': 'confirmed'}
    )
    if not created:
        if booking.status == 'confirmed':
            return Response({'success': False, 'message': 'Already booked.'}, status=400)
        booking.status = 'confirmed'
        booking.save(update_fields=['status'])
    return Response(
        {'success': True, 'data': ClassBookingSerializer(booking).data,
         'message': 'Class booked.'},
        status=status.HTTP_201_CREATED,
    )


@api_view(['PATCH'])
@permission_classes([IsMember])
def cancel_booking(request, class_id):
    member = request.user.member_profile
    booking = get_object_or_404(
        ClassBooking, gym_class_id=class_id, gym_class__gym=member.gym, member=member
    )
    booking.status = 'cancelled'
    booking.save(update_fields=['status'])
    return Response({'success': True, 'data': None, 'message': 'Booking cancelled.'})


@api_view(['GET'])
@permission_classes([IsMember])
def my_bookings(request):
    bookings = ClassBooking.objects.filter(member=request.user.member_profile).select_related(
        'gym_class__gym', 'member__user'
    ).order_by('-booked_at')
    return Response({'success': True,
                     'data': ClassBookingSerializer(bookings, many=True).data,
                     'message': 'OK'})


@api_view(['GET'])
@permission_classes([IsAdmin])
def class_roster(request, class_id):
    qs = GymClass.objects.all()
    if request.user.role == 'admin':
        qs = qs.filter(gym_id__in=_admin_gym_ids(request.user))
    gym_class = get_object_or_404(qs, id=class_id)
    bookings = gym_class.bookings.filter(status='confirmed').select_related(
        'member__user', 'gym_class__gym'
    )
    return Response({'success': True,
                     'data': ClassBookingSerializer(bookings, many=True).data,
                     'message': 'OK'})
