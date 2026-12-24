from rest_framework import serializers

from theatre.models import (
    TheatreHall, HallSection, Genre, Author, Actor, Role, Production,
    Performance, PerformanceCast, PerformanceSectionPrice, Ticket,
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


class GenreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Genre
        fields = (
            "id",
            "name",
        )


class AuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Author
        fields = (
            "id",
            "full_name"
        )


class ActorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Actor
        fields = (
            "id",
            "full_name"
        )


class RoleSerializer(serializers.ModelSerializer):
    production = serializers.SlugRelatedField(
        read_only=True,
        slug_field="title"
    )

    class Meta:
        model = Role
        fields = (
            "id",
            "name",
            "production"
        )


class ProductionSerializer(serializers.ModelSerializer):
    genres = GenreSerializer(
        many=True,
        read_only=True,
    )
    authors = AuthorSerializer(
        many=True,
        read_only=True,
    )

    class Meta:
        model = Production
        fields = (
            "id",
            "title",
            "genres",
            "authors",
            "duration"
        )


class UpcomingPerformanceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Performance
        fields = (
            "id",
            "show_time"
        )



class ProductionDetailSerializer(ProductionSerializer):
    roles = serializers.SlugRelatedField(
        many=True,
        read_only=True,
        slug_field="name"
    )
    upcoming_performances = UpcomingPerformanceSerializer(
        many=True,
        read_only=True,
    )

    class Meta:
        model = Production
        fields = (
            "id",
            "title",
            "genres",
            "authors",
            "roles",
            "description",
            "duration",
            "upcoming_performances"
        )


class PerformanceSerializer(serializers.ModelSerializer):
    production = serializers.SlugRelatedField(
        read_only=True,
        slug_field="title"
    )
    theatre_hall = serializers.SlugRelatedField(
        read_only=True,
        slug_field="name"
    )

    class Meta:
        model = Performance
        fields = (
            "id",
            "production_id",
            "production",
            "theatre_hall",
            "show_time"
        )


class PerformanceCastSerializer(serializers.ModelSerializer):
    role = serializers.SlugRelatedField(
        read_only=True,
        slug_field="name"
    )
    actor = ActorSerializer(
        read_only=True,
    )

    class Meta:
        model = PerformanceCast
        fields = (
            "id",
            "role",
            "actor"
        )


class PerformanceDetailSerializer(PerformanceSerializer):
    cast = PerformanceCastSerializer(
        many=True,
        read_only=True,
        source="performance_casts"
    )

    class Meta:
        model = Performance
        fields = (
            "id",
            "production_id",
            "production",
            "theatre_hall",
            "show_time",
            "cast",
        )


class ActorPerformanceSerializer(serializers.ModelSerializer):
    production = serializers.SlugRelatedField(
        read_only=True,
        slug_field="title",
        source="performance.production"
    )
    show_time = serializers.DateTimeField(
        read_only=True,
        source="performance.show_time"
    )
    role = serializers.SlugRelatedField(
        read_only=True,
        slug_field="name"
    )

    class Meta:
        model = PerformanceCast
        fields = (
            "performance_id",
            "production",
            "show_time",
            "role"
        )


class ActorDetailSerializer(ActorSerializer):
    upcoming_performances = ActorPerformanceSerializer(
        many=True,
        read_only=True,
    )

    class Meta:
        model = Actor
        fields = (
            "id",
            "full_name",
            "upcoming_performances"
        )


class PerformanceSectionPriceSerializer(serializers.ModelSerializer):
    hall_section = serializers.SlugRelatedField(
        read_only=True,
        slug_field="name"
    )

    class Meta:
        model = PerformanceSectionPrice
        fields = (
            "hall_section_id",
            "hall_section",
            "price"
        )


class TakenSeatSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ticket
        fields = (
            "hall_section_id",
            "row",
            "seat"
        )


class PerformanceSeatsSerializer(PerformanceSerializer):
    theatre_hall = TheatreHallDetailSerializer(
        read_only=True
    )
    section_prices = PerformanceSectionPriceSerializer(
        many=True,
        read_only=True,
        source="performance_prices"
    )
    taken_seats = TakenSeatSerializer(
        many=True,
        read_only=True,
        source="tickets"
    )

    class Meta:
        model = Performance
        fields = (
            "id",
            "production",
            "show_time",
            "theatre_hall",
            "section_prices",
            "taken_seats",
        )