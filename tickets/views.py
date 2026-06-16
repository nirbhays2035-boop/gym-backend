from django.shortcuts import get_object_or_404
from rest_framework import filters, generics, status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from core.permissions import IsAdmin, IsMember
from gyms.models import Gym, Staff
from .models import SupportTicket, TicketMessage
from .serializers import SupportTicketSerializer, TicketMessageSerializer


def _visible_tickets(user):
    qs = SupportTicket.objects.select_related('gym', 'created_by').prefetch_related('messages__sender')
    if user.role == 'member':
        return qs.filter(created_by=user)
    if user.role == 'admin':
        gym_ids = Staff.objects.filter(user=user, is_active=True).values_list('gym_id', flat=True)
        return qs.filter(gym_id__in=gym_ids)
    return qs


class TicketListCreateView(generics.ListCreateAPIView):
    serializer_class = SupportTicketSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['title', 'status']

    def get_permissions(self):
        return [IsMember()] if self.request.user.role == 'member' else [IsAdmin()]

    def get_queryset(self):
        return _visible_tickets(self.request.user)

    def list(self, request, *args, **kwargs):
        data = self.get_serializer(self.filter_queryset(self.get_queryset()), many=True).data
        return Response({'success': True, 'data': data, 'message': 'OK'})

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        if request.user.role == 'member':
            gym = request.user.member_profile.gym
            if gym is None:
                return Response({'success': False, 'message': 'Member gym not found.'}, status=400)
        else:
            gym = get_object_or_404(Gym, id=request.data.get('gym'))
            if request.user.role == 'admin' and not Staff.objects.filter(
                user=request.user, gym=gym, is_active=True
            ).exists():
                return Response({'success': False, 'message': 'Not allowed.'}, status=403)

        ticket = serializer.save(created_by=request.user, gym=gym)
        body = request.data.get('message', '').strip()
        if body:
            TicketMessage.objects.create(ticket=ticket, sender=request.user, body=body)
        return Response(
            {'success': True, 'data': self.get_serializer(ticket).data,
             'message': 'Ticket created.'},
            status=status.HTTP_201_CREATED,
        )


class TicketDetailView(generics.RetrieveUpdateAPIView):
    serializer_class = SupportTicketSerializer
    lookup_field = 'id'

    def get_permissions(self):
        return [IsMember()] if self.request.user.role == 'member' else [IsAdmin()]

    def get_queryset(self):
        return _visible_tickets(self.request.user)

    def retrieve(self, request, *args, **kwargs):
        return Response({'success': True, 'data': self.get_serializer(self.get_object()).data,
                         'message': 'OK'})

    def update(self, request, *args, **kwargs):
        if request.user.role == 'member':
            return Response({'success': False, 'message': 'Not allowed.'}, status=403)
        ticket = self.get_object()
        new_status = request.data.get('status')
        valid_statuses = dict(SupportTicket.STATUS_CHOICES)
        if new_status not in valid_statuses:
            return Response({'success': False, 'message': 'Invalid ticket status.'}, status=400)
        ticket.status = new_status
        ticket.save(update_fields=['status', 'updated_at'])
        return Response({'success': True, 'data': self.get_serializer(ticket).data,
                         'message': 'Ticket updated.'})


@api_view(['POST'])
def reply_ticket(request, ticket_id):
    if request.user.role not in ('member', 'admin', 'super_admin'):
        return Response({'success': False, 'message': 'Not allowed.'}, status=403)
    ticket = get_object_or_404(_visible_tickets(request.user), id=ticket_id)
    body = request.data.get('body', '').strip()
    if not body:
        return Response({'success': False, 'message': 'Message body required.'}, status=400)
    msg = TicketMessage.objects.create(ticket=ticket, sender=request.user, body=body)
    if ticket.status != 'closed':
        ticket.status = 'in_progress'
        ticket.save(update_fields=['status', 'updated_at'])
    return Response({'success': True, 'data': TicketMessageSerializer(msg).data,
                     'message': 'Reply sent.'})
