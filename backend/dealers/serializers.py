from rest_framework import serializers
from .models import DealerApplication


class DealerApplicationSerializer(serializers.ModelSerializer):
    class Meta:
        model = DealerApplication
        fields = [
            "id", "company_name", "trade_license", "phone", "address",
            "status", "notes", "created_at",
        ]
        read_only_fields = ["id", "status", "notes", "created_at"]
