from rest_framework import serializers
from .models import User, Service, Booking

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)
    class Meta:
        model = User
        fields = ["id", "username", "email", "password"]
    def create(self, validated_data):
        return User.objects.create_user(**validated_data)

class ProfileSerializer(serializers.ModelSerializer):
    is_staff_member = serializers.SerializerMethodField()
    class Meta:
        model = User
        fields = ["id", "username", "email", "user_type", "counter_name", "is_staff_member"]
    def get_is_staff_member(self, obj):
        return obj.user_type == "staff"

class ServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Service
        fields = "__all__"

class BookingSerializer(serializers.ModelSerializer):
    position_in_queue = serializers.SerializerMethodField()
    now_serving = serializers.SerializerMethodField()
    can_cancel = serializers.SerializerMethodField()
    class Meta:
        model = Booking
        fields = ["id", "service", "service_name", "service_department", "booking_date",
                  "slot_time", "token_number", "status", "fee_charged", "visitor_name",
                  "visitor_phone", "notes", "position_in_queue", "now_serving", "can_cancel"]
        read_only_fields = ["service_name", "service_department", "token_number", "status",
                            "fee_charged", "position_in_queue", "now_serving", "can_cancel"]
    def get_position_in_queue(self, obj):
        if obj.status in ["served", "cancelled", "no_show"]:
            return None
        return Booking.objects.filter(service=obj.service, booking_date=obj.booking_date,
            token_number__lte=obj.token_number).exclude(status__in=["cancelled", "no_show", "served"]).count()
    def get_now_serving(self, obj):
        current = Booking.objects.filter(service=obj.service, booking_date=obj.booking_date,
            status="serving").first()
        return current.token_number if current else None
    def get_can_cancel(self, obj):
        return obj.status == "booked"
