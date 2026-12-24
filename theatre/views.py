from datetime import timedelta

from django.db.models import Prefetch
from django.utils import timezone

from rest_framework.viewsets import GenericViewSet
from rest_framework import mixins

from theatre.models import (
    TheatreHall, Actor, Production, Performance, PerformanceStatus,
    PerformanceCast
)
from theatre.serializers import (
    TheatreHallSerializer, TheatreHallDetailSerializer,
    ActorSerializer, ProductionSerializer, ProductionDetailSerializer,
    PerformanceSerializer, PerformanceDetailSerializer, ActorDetailSerializer,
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

    def get_serializer_class(self):
        if self.action == "retrieve":
            return ActorDetailSerializer

        return ActorSerializer

    def get_queryset(self):
        queryset = super().get_queryset()

        if self.action == "retrieve":
            now = timezone.now()
            end_date = now + timedelta(days=31)
            upcoming_performances = Prefetch(
                "performance_casts",
                queryset=PerformanceCast.objects.filter(
                    performance__show_time__gt=now,
                    performance__show_time__lte=end_date,
                    performance__status=PerformanceStatus.SCHEDULED
                )
                .select_related(
                    "role",
                    "performance__production"
                ),
                to_attr="upcoming_performances",
            )
            queryset = queryset.prefetch_related(upcoming_performances)

        return queryset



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
        queryset = super().get_queryset()

        if self.action == "retrieve":
            now = timezone.now()
            end_date = now + timedelta(days=31)
            upcoming_performances = Prefetch(
                "performances",
                queryset=Performance.objects.filter(
                    show_time__gt=now,
                    show_time__lte=end_date,
                    status=PerformanceStatus.SCHEDULED
                ),
                to_attr="upcoming_performances",
            )
            queryset = queryset.prefetch_related(upcoming_performances, "roles")

        return queryset


class PerformanceViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    GenericViewSet
):
    queryset = Performance.objects.select_related(
            "production",
            "theatre_hall",
        )
    serializer_class = PerformanceSerializer

    def get_serializer_class(self):
        if self.action == "retrieve":
            return PerformanceDetailSerializer

        return PerformanceSerializer

    def get_queryset(self):
        queryset = super().get_queryset()

        if self.action == "retrieve":
            available_casts = Prefetch(
                "performance_casts",
                queryset=PerformanceCast.objects.select_related(
                    "role",
                    "actor"

                )
            )
            queryset = queryset.prefetch_related(available_casts)

        return queryset
