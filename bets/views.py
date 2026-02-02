from rest_framework import generics

from . import models, permissions, serializers


class BetListView(generics.ListCreateAPIView):
    queryset = models.Bet.objects.all()
    serializer_class = serializers.BetSerializer
    permission_classes = [permissions.IsManagerOrReadOnlyPermission]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class BetDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = models.Bet.objects.all()
    serializer_class = serializers.BetSerializer
    permission_classes = [permissions.IsManagerOrReadOnlyPermission]
