from rest_framework import serializers

from .models import User


class PromoteToManagerSerializer(serializers.Serializer):
    user = serializers.PrimaryKeyRelatedField(queryset=User.objects.all())


class ProfileSerializer(serializers.ModelSerializer):
    role = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ("id", "username", "email", "role", "balance")
        read_only_fields = ("id", "username", "email", "role", "balance")

    def get_role(self, obj):
        return "manager" if obj.is_manager else "user"
