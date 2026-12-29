from django.db import IntegrityError, transaction
from django.db.models.deletion import RestrictedError
from django.http import JsonResponse
from kombu.exceptions import OperationalError
from rest_framework import mixins, status, viewsets
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from .models import Category, Drink, Event
from .serializers import CategorySerializer, DrinkSerializer, EventSerializer
from .tasks import process_event

def health(request):
    return JsonResponse({"service": "drinks-api", "status": "ok"})

class Owned:
    def get_queryset(self):
        return self.queryset.filter(owner=self.request.user)
    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

class CategoryViewSet(Owned, viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

    def perform_create(self, serializer):
        try:
            with transaction.atomic():
                super().perform_create(serializer)
        except IntegrityError:
            raise ValidationError({"name": "You already have a category with this name."})

    def perform_update(self, serializer):
        try:
            with transaction.atomic():
                serializer.save()
        except IntegrityError:
            raise ValidationError({"name": "You already have a category with this name."})

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except RestrictedError:
            return Response({"detail":"Reassign or remove this category's drinks first."}, status=409)

class DrinkViewSet(Owned, viewsets.ModelViewSet):
    queryset = Drink.objects.select_related("category")
    serializer_class = DrinkSerializer

class EventViewSet(Owned, mixins.CreateModelMixin, mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    queryset = Event.objects.all()
    serializer_class = EventSerializer

    def create(self, request, *args, **kwargs):
        data = {"payload": request.data} if request.path.rstrip("/") == "/whurl" else request.data
        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)
        event = serializer.save(owner=request.user)
        try:
            process_event.delay(event.pk)
        except OperationalError:
            # The event is stored, so do not imply it was lost. Operators can requeue its id.
            return Response({"id":event.pk, "state":"pending", "detail":"Stored, but queue dispatch failed."}, status=503)
        event.refresh_from_db()
        return Response(self.get_serializer(event).data, status=status.HTTP_202_ACCEPTED)
