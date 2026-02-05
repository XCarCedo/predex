from rest_framework import serializers

from .models import User


class PromoteToManagerSerializer(serializers.Serializer):
    user = serializers.PrimaryKeyRelatedField(queryset=User.objects.all())


class ChargeSerializer(serializers.Serializer):
    amount = serializers.DecimalField(max_digits=10, decimal_places=2)


class ProfileSerializer(serializers.ModelSerializer):
    role = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ("id", "username", "email", "role", "balance")
        read_only_fields = ("id", "username", "email", "role", "balance")

    def get_role(self, obj) -> str:
        return "manager" if obj.is_manager or obj.is_staff else "user"
