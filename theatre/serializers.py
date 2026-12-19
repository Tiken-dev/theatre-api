from rest_framework import serializers

from theatre.models import (
    TheatreHall,
    HallSection,
)


class HallSectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = HallSection
        fields = (
            "id",
            "name",
            "rows",
            "seats_in_row",
            "section_capacity"
        )


class TheatreHallSerializer(serializers.ModelSerializer):
    class Meta:
        model = TheatreHall
        fields = (
            "id",
            "name",
            "hall_capacity"
        )


class TheatreHallDetailSerializer(TheatreHallSerializer):
    hall_sections = HallSectionSerializer(
        many=True,
        read_only=True,
    )

    class Meta:
        model = TheatreHall
        fields = (
            "id",
            "name",
            "hall_sections",
            "hall_capacity",
        )
