from rest_framework.viewsets import GenericViewSet
from rest_framework import viewsets, mixins

from theatre.models import (
    TheatreHall,
    HallSection,
)
from theatre.serializers import (
    TheatreHallSerializer,
    TheatreHallDetailSerializer,
    HallSectionSerializer,
)


class TheatreHallViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    GenericViewSet
):
    queryset = TheatreHall.objects.prefetch_related("hall_sections")
    serializer_class = TheatreHallSerializer

    def get_serializer_class(self):
        if self.action == "list":
            return TheatreHallSerializer

        if self.action == "retrieve":
            return TheatreHallDetailSerializer

        return TheatreHallSerializer
