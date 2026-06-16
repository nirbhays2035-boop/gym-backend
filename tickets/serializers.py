from rest_framework import serializers

from .models import SupportTicket, TicketMessage


class TicketMessageSerializer(serializers.ModelSerializer):
    sender_name = serializers.CharField(source='sender.full_name', read_only=True)
    sender_role = serializers.CharField(source='sender.role', read_only=True)

    class Meta:
        model = TicketMessage
        fields = ['id', 'sender_name', 'sender_role', 'body', 'created_at']
        read_only_fields = ['id', 'created_at']


class SupportTicketSerializer(serializers.ModelSerializer):
    messages = TicketMessageSerializer(many=True, read_only=True)
    created_by_name = serializers.CharField(source='created_by.full_name', read_only=True)
    message_count = serializers.IntegerField(source='messages.count', read_only=True)
    gym_name = serializers.CharField(source='gym.name', read_only=True)

    class Meta:
        model = SupportTicket
        fields = [
            'id', 'gym', 'gym_name', 'created_by_name', 'title', 'status',
            'priority', 'message_count', 'messages', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'gym', 'status', 'created_at', 'updated_at']
