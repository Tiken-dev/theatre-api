from rest_framework.viewsets import GenericViewSet
from rest_framework import mixins

from theatre.models import (
    TheatreHall, Actor, Production,
)
from theatre.serializers import (
    TheatreHallSerializer, TheatreHallDetailSerializer,
    ActorSerializer, ProductionSerializer, ProductionDetailSerializer,
)


class TheatreHallViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    GenericViewSet
):
    queryset = TheatreHall.objects.prefetch_related("hall_sections")
    serializer_class = TheatreHallSerializer

    def get_serializer_class(self):
        if self.action == "retrieve":
            return TheatreHallDetailSerializer

        return TheatreHallSerializer


class ActorViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    GenericViewSet
):
    queryset = Actor.objects.all()
    serializer_class = ActorSerializer


class ProductionViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    GenericViewSet
):
    queryset = Production.objects.prefetch_related(
        "genres", "authors"
    )
    serializer_class = ProductionSerializer

    def get_serializer_class(self):
        if self.action == "retrieve":
            return ProductionDetailSerializer

        return ProductionSerializer

    def get_queryset(self):
        queryset = self.queryset

        if self.action == "retrieve":
            queryset = queryset.prefetch_related("roles")

        return queryset
