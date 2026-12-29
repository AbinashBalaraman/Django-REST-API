from rest_framework import serializers
from .models import Category, Drink, Event

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name"]

    def validate_name(self, name):
        qs = Category.objects.filter(owner=self.context["request"].user, name=name)
        if self.instance is not None:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("You already have a category with this name.")
        return name

class DrinkSerializer(serializers.ModelSerializer):
    class Meta:
        model = Drink
        fields = ["id", "category", "name", "description"]
    def get_fields(self):
        fields = super().get_fields()
        request = self.context.get("request")
        fields["category"].queryset = (Category.objects.filter(owner=request.user)
            if request and request.user.is_authenticated else Category.objects.none())
        return fields

class EventSerializer(serializers.ModelSerializer):
    class Meta:
        model = Event
        fields = ["id", "payload", "state", "received_at", "processed_at"]
        read_only_fields = ["state", "received_at", "processed_at"]
    def validate_payload(self, payload):
        if not isinstance(payload, dict) or not payload:
            raise serializers.ValidationError("Supply a nonempty JSON object.")
        return payload
