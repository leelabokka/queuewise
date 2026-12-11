from datetime import date
from django.db import transaction, IntegrityError
from django.db.models import Max
from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from .models import User, Service, Booking
from .serializers import RegisterSerializer, ProfileSerializer, ServiceSerializer, BookingSerializer
from .permissions import IsStaffMember

SLOT_TIMES = ["09:00", "10:00", "11:00", "12:00", "14:00", "15:00", "16:00", "17:00"]

class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return Response({"message": "Account created!"}, status=status.HTTP_201_CREATED)

class ProfileView(generics.RetrieveAPIView):
    serializer_class = ProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    def get_object(self):
        return self.request.user

class ServiceListView(generics.ListAPIView):
    serializer_class = ServiceSerializer
    queryset = Service.objects.all().order_by("id")
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["category", "department", "mode", "is_priority"]
    search_fields = ["name", "department"]
    ordering_fields = ["fee", "rating", "name"]
    def get_queryset(self):
        qs = super().get_queryset()
        rating = self.request.query_params.get("rating")
        if rating:
            qs = qs.filter(rating__gte=rating)
        if self.request.query_params.get("is_priority") == "true" and not self.request.user.is_authenticated:
            return Service.objects.none()
        return qs

class ServiceDetailView(generics.RetrieveAPIView):
    queryset = Service.objects.all()
    serializer_class = ServiceSerializer
    def get_object(self):
        obj = super().get_object()
        if obj.is_priority and not self.request.user.is_authenticated:
            from rest_framework.exceptions import NotFound
            raise NotFound()
        return obj

@api_view(["GET"])
def departments(request):
    return Response(list(Service.objects.values_list("department", flat=True).distinct()))

@api_view(["GET"])
def availability(request, service_id):
    service = get_object_or_404(Service, pk=service_id)
    raw_date = request.query_params.get("date")
    try:
        chosen_date = date.fromisoformat(raw_date)
    except (TypeError, ValueError):
        return Response({"date": ["Use YYYY-MM-DD format."]}, status=400)
    slots = []
    for slot in SLOT_TIMES:
        used = Booking.objects.filter(service=service, booking_date=chosen_date,
            slot_time=slot).exclude(status__in=["cancelled", "no_show"]).count()
        slots.append({"slot_time": slot, "booked": used,
                      "remaining": max(service.capacity_per_slot - used, 0),
                      "is_full": used >= service.capacity_per_slot})
    return Response(slots)

class BookingListCreateView(generics.ListCreateAPIView):
    serializer_class = BookingSerializer
    permission_classes = [permissions.IsAuthenticated]
    def get_queryset(self):
        return Booking.objects.filter(user=self.request.user).select_related("service")
    def create(self, request, *args, **kwargs):
        service_id = request.data.get("service")
        slot_time = request.data.get("slot_time")
        raw_date = request.data.get("booking_date")
        visitor_name = request.data.get("visitor_name", "")
        visitor_phone = request.data.get("visitor_phone", "")
        notes = request.data.get("notes", "")
        service = get_object_or_404(Service, pk=service_id)
        try:
            chosen_date = date.fromisoformat(raw_date)
        except (TypeError, ValueError):
            return Response({"booking_date": ["Use YYYY-MM-DD format."]}, status=400)
        if chosen_date < date.today():
            return Response({"booking_date": ["Past dates are not allowed."]}, status=400)
        if slot_time not in SLOT_TIMES:
            return Response({"slot_time": ["Choose a valid slot."]}, status=400)
        if service.is_priority and not request.user.is_authenticated:
            return Response({"detail": "Authentication required."}, status=401)
        try:
            with transaction.atomic():
                locked_service = Service.objects.select_for_update().get(pk=service.pk)
                qs = Booking.objects.filter(service=locked_service, booking_date=chosen_date,
                                            slot_time=slot_time).exclude(status__in=["cancelled", "no_show"])
                if qs.count() >= locked_service.capacity_per_slot:
                    return Response({"detail": "This slot is full. Choose another slot."}, status=409)
                last = Booking.objects.filter(service=locked_service, booking_date=chosen_date).aggregate(
                    value=Max("token_number"))["value"] or 0
                booking = Booking.objects.create(
                    service=locked_service, user=request.user, booking_date=chosen_date,
                    slot_time=slot_time, token_number=last + 1, fee_charged=locked_service.fee,
                    service_name=locked_service.name, service_department=locked_service.department,
                    visitor_name=visitor_name, visitor_phone=visitor_phone, notes=notes)
        except IntegrityError:
            return Response({"detail": "Please retry your booking."}, status=409)
        return Response(BookingSerializer(booking).data, status=201)

class BookingDetailView(generics.RetrieveAPIView):
    serializer_class = BookingSerializer
    permission_classes = [permissions.IsAuthenticated]
    def get_queryset(self):
        return Booking.objects.filter(user=self.request.user)

@api_view(["POST"])
@permission_classes([permissions.IsAuthenticated])
def cancel_booking(request, booking_id):
    booking = get_object_or_404(Booking, pk=booking_id, user=request.user)
    if booking.status != "booked":
        return Response({"detail": "Only bookings not yet called can be cancelled."}, status=400)
    booking.status = "cancelled"
    booking.save(update_fields=["status"])
    return Response(status=204)

@api_view(["GET"])
@permission_classes([IsStaffMember])
def counter_queue(request):
    raw_date = request.query_params.get("date", date.today().isoformat())
    try:
        chosen_date = date.fromisoformat(raw_date)
    except ValueError:
        return Response({"date": ["Use YYYY-MM-DD format."]}, status=400)
    qs = Booking.objects.filter(service__counter=request.user, booking_date=chosen_date).exclude(
        status__in=["cancelled", "no_show"]).order_by("token_number")
    return Response(BookingSerializer(qs, many=True).data)

@api_view(["POST"])
@permission_classes([IsStaffMember])
def advance_booking(request, booking_id):
    booking = get_object_or_404(Booking, pk=booking_id, service__counter=request.user)
    transitions = {"booked": "checked_in", "checked_in": "serving", "serving": "served"}
    next_status = transitions.get(booking.status)
    if not next_status:
        return Response({"detail": "This booking cannot be advanced."}, status=400)
    if next_status == "serving" and Booking.objects.filter(
        service__counter=request.user, booking_date=booking.booking_date, status="serving"
    ).exists():
        return Response({"detail": "Another token is currently serving."}, status=400)
    booking.status = next_status
    if next_status == "served":
        from django.utils import timezone
        booking.served_at = timezone.now()
    booking.save()
    return Response(BookingSerializer(booking).data)

@api_view(["POST"])
@permission_classes([IsStaffMember])
def no_show_booking(request, booking_id):
    booking = get_object_or_404(Booking, pk=booking_id, service__counter=request.user)
    if booking.status not in ["booked", "checked_in"]:
        return Response({"detail": "This booking cannot be marked no-show."}, status=400)
    booking.status = "no_show"
    booking.save(update_fields=["status"])
    return Response(BookingSerializer(booking).data)
