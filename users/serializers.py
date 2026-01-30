from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from .models import User


class PromoteToManagerSerializer(serializers.Serializer):
    user = serializers.PrimaryKeyRelatedField(queryset=User.objects.all())
