from rest_framework import serializers

from .models import Attendance


class AttendanceSerializer(serializers.ModelSerializer):
    gym_name = serializers.CharField(source='gym.name', read_only=True)
    duration_minutes = serializers.IntegerField(read_only=True)

    class Meta:
        model = Attendance
        fields = ['id', 'gym_name', 'check_in', 'check_out', 'logged_by', 'duration_minutes']
