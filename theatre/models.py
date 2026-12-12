from datetime import timedelta
from decimal import Decimal

from django.core.exceptions import ValidationError, ObjectDoesNotExist
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Q
from django.utils import timezone

from theatre_service import settings


class Person(models.Model):
    first_name = models.CharField(max_length=255)
    last_name = models.CharField(max_length=255)

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"

    def __str__(self) -> str:
        return self.full_name

    class Meta:
        abstract = True
        ordering = ["last_name", "first_name"]


class TheatreHall(models.Model):
    name = models.CharField(max_length=255, unique=True)

    def __str__(self) -> str:
        return self.name

    class Meta:
        ordering = ["name"]

    @property
    def hall_capacity(self) -> int:
        sections = self.hall_sections.all()
        return sum(section.section_capacity for section in sections)



class HallSection(models.Model):
    theatre_hall = models.ForeignKey(
        TheatreHall,
        on_delete=models.CASCADE,
        related_name="hall_sections",
    )
    name = models.CharField(max_length=255)
    rows = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    seats_in_row = models.PositiveIntegerField(validators=[MinValueValidator(1)])

    def __str__(self) -> str:
        return f"{self.name} from {self.theatre_hall.name}"

    @property
    def section_capacity(self) -> int:
        return self.rows * self.seats_in_row

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["theatre_hall", "name"],
                name="unique_theatre_hall_section",
                violation_error_message="Theatre hall section already exists."
            )
        ]


class Genre(models.Model):
    name = models.CharField(max_length=255, unique=True)

    def __str__(self) -> str:
        return self.name

    class Meta:
        ordering = ["name"]


class Author(Person):
    pass


class Production(models.Model):
    title = models.CharField(max_length=255, unique=True)
    authors = models.ManyToManyField(Author, related_name="productions")
    genres = models.ManyToManyField(Genre, related_name="productions")
    description = models.TextField(blank=True)
    duration = models.PositiveIntegerField(validators=[MinValueValidator(1)])

    def __str__(self) -> str:
        return self.title

    class Meta:
        ordering = ["title"]


class Role(models.Model):
    name = models.CharField(max_length=255)
    production = models.ForeignKey(
        Production,
        on_delete=models.CASCADE,
        related_name="roles",
    )

    def __str__(self) -> str:
        return f"{self.name} - ({self.production.title})"

    class Meta:
        ordering = ["production__title", "name"]
        constraints = [
            models.UniqueConstraint(
                fields=["production", "name"],
                name="unique_production_role",
            )
        ]


class Actor(Person):
    pass


class PerformanceStatus(models.TextChoices):
    SCHEDULED = "scheduled", "Scheduled"
    CANCELED = "canceled", "Canceled"
    POSTPONED = "postponed", "Postponed"


class Performance(models.Model):
    production = models.ForeignKey(
        Production,
        related_name="performances",
        on_delete=models.PROTECT,
    )
    theatre_hall = models.ForeignKey(
        TheatreHall,
        related_name="performances",
        on_delete=models.PROTECT,
    )
    show_time = models.DateTimeField()
    status = models.CharField(
        max_length=20,
        choices=PerformanceStatus.choices,
        default=PerformanceStatus.SCHEDULED,
    )

    class Meta:
        ordering = ["-show_time"]
        constraints = [
            models.UniqueConstraint(
                fields=["theatre_hall", "show_time"],
                condition=Q(status=PerformanceStatus.SCHEDULED),
                name="unique_theatre_hall_show"
            )
        ]

    @property
    def has_started(self) -> bool:
        return self.show_time <= timezone.now()

    def validate_show_time(self) -> None:
        if not self.show_time:
            return
        if self.has_started and self._state.adding:
            raise ValidationError(
                {
                    "show_time": (
                        "Cannot schedule a performance in the past."
                    )
                }
            )
        elif self.has_started and not self._state.adding:
            existing_show_time = (
                Performance.objects
                .values_list("show_time", flat=True)
                .get(pk=self.pk)
            )
            if existing_show_time != self.show_time:
                raise ValidationError(
                    {
                        "show_time": (
                            "Cannot reschedule a performance "
                            "to a past date and time."
                        )
                    }
                )



    def validate_show_time_overlap(self) -> None:  # TODO: add docstring to validation methods
        if self.status != PerformanceStatus.SCHEDULED:
            return
        if not all((self.show_time, self.production_id, self.theatre_hall_id)):
            return
        scheduled_shows = (
            Performance.objects.filter(
                status=PerformanceStatus.SCHEDULED,
                theatre_hall=self.theatre_hall,
                show_time__date=timezone.localtime(self.show_time).date()
            )
            .select_related("production")
            .exclude(pk=self.pk)
        )

        new_start = self.show_time
        new_end = new_start + timedelta(minutes=self.production.duration)

        for show in scheduled_shows:
            existing_start = show.show_time
            existing_end = existing_start + timedelta(minutes=show.production.duration)

            if new_end > existing_start and new_start < existing_end:
                raise ValidationError(
                    {
                        "show_time": (
                            f"The {self.theatre_hall.name} is already booked "
                            f"for '{show.production.title}' "
                            f"from {timezone.localtime(existing_start):%Y-%m-%d %H:%M} "
                            f"to {timezone.localtime(existing_end):%Y-%m-%d %H:%M}"
                        )
                    }
                )

    def clean(self) -> None:
        super().clean()
        self.validate_show_time()
        self.validate_show_time_overlap()

    def save(self, *args, **kwargs) -> None:
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return (
            f"Production: {self.production.title} "
            f"in {self.theatre_hall.name} "
            f"at {timezone.localtime(self.show_time):%Y-%m-%d %H:%M}"
        )


class PerformanceCast(models.Model):
    performance = models.ForeignKey(
        Performance,
        on_delete=models.CASCADE,
        related_name="performance_casts",
    )
    role = models.ForeignKey(
        Role,
        on_delete=models.PROTECT,
        related_name="performance_casts",
    )
    actor = models.ForeignKey(
        Actor,
        on_delete=models.PROTECT,
        related_name="performance_casts",
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["performance", "role"],
                name="unique_performance_cast_role",
            )
        ]
        ordering = [
            "-performance__show_time",
            "performance_id",
            "role__name"
        ]

    def __str__(self) -> str:
        show_time = timezone.localtime(self.performance.show_time)
        return (
            f"Performance: {self.performance.production.title} "
            f"in {self.performance.theatre_hall.name} "
            f"at {show_time:%Y-%m-%d %H:%M}; "
            f"Role: {self.role.name}; "
            f"Actor: {self.actor.full_name}."
        )

    def validate_role_production(self) -> None:
        if not all((self.role_id, self.performance_id)):
            return
        if self.performance.production_id != self.role.production_id:
            raise ValidationError(
                {
                    "role": (
                        f"The role {self.role.name} "
                        f"belongs to {self.role.production.title}, "
                        f"not to {self.performance.production.title}"
                    )
                }
            )

    def validate_performance_status(self) -> None:
        if not self.performance_id:
            return
        if self.performance.status == PerformanceStatus.CANCELED:
            raise ValidationError(
                {
                    "performance": (
                        "Cannot create or modify cast assignments "
                        "for a canceled performance."
                    )
                }
            )

    def validate_performance_show_time(self) -> None:
        if not self.performance_id:
            return
        if self.performance.has_started:
            raise ValidationError(
                {
                    "performance": (
                        "Cannot create or modify cast assignments "
                        "for a performance that has already started."
                    )
                }
            )

    def clean(self) -> None:
        super().clean()
        self.validate_role_production()
        self.validate_performance_status()
        self.validate_performance_show_time()

    def save(self, *args, **kwargs) -> None:
        self.full_clean()
        super().save(*args, **kwargs)


class PerformanceSectionPrice(models.Model):
    performance = models.ForeignKey(
        Performance,
        on_delete=models.PROTECT,
        related_name="performance_prices",
    )
    hall_section = models.ForeignKey(
        HallSection,
        on_delete=models.PROTECT,
        related_name="performance_prices",
    )
    price = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        validators=[MinValueValidator(Decimal(1))],
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["performance", "hall_section"],
                name="unique_performance_section_price",
            ),
            models.CheckConstraint(
                condition=Q(price__gte=1),
                name="performance_section_price_gte_1"
            )
        ]
        ordering = [
            "-performance__show_time__date",
            "performance__theatre_hall__name",
            "-performance__show_time",
            "performance_id",
            "hall_section__name",
        ]

    def validate_hall_section(self) -> None:
        if not all((self.performance_id, self.hall_section_id)):
            return
        if (
            self.performance.theatre_hall_id
            != self.hall_section.theatre_hall_id
        ):
            raise ValidationError(
                {
                    "hall_section": (
                        f"The selected hall section belongs to "
                        "a different theatre hall: " 
                        f"{self.hall_section.theatre_hall.name}"
                    )
                }
            )

    def validate_performance_status(self) -> None:
        if not self.performance_id:
            return
        if self.performance.status == PerformanceStatus.CANCELED:
            raise ValidationError(
                {
                    "performance": (
                        "Cannot create or modify price assignments "
                        "for a canceled performance."
                    )
                }
            )

    def validate_performance_show_time(self) -> None:
        if not self.performance_id:
            return
        if self.performance.has_started:
            raise ValidationError(
                {
                    "performance": (
                        "Cannot create or modify price assignments "
                        "for a performance that has already started."
                    )
                }
            )

    def clean(self) -> None:
        super().clean()
        self.validate_hall_section()
        self.validate_performance_status()
        self.validate_performance_show_time()

    def save(self, *args, **kwargs) -> None:
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        show_time = timezone.localtime(self.performance.show_time)
        return (
            f"{self.performance.production.title} - "
            f"{self.hall_section.theatre_hall.name} - "
            f"{self.hall_section.name} - "
            f"{show_time:%Y-%m-%d %H:%M} - "
            f"{self.price} UAH"
        )


class Reservation(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="reservations",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user} - {self.created_at}"

    class Meta:
        ordering = ["-created_at"]


class Ticket(models.Model):
    performance = models.ForeignKey(
        Performance,
        on_delete=models.PROTECT,
        related_name="tickets",
    )
    hall_section = models.ForeignKey(
        HallSection,
        on_delete=models.PROTECT,
        related_name="tickets",
    )
    reservation = models.ForeignKey(
        Reservation,
        on_delete=models.CASCADE,
        related_name="tickets",
    )
    row = models.PositiveIntegerField()
    seat = models.PositiveIntegerField()
    price = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        validators=[MinValueValidator(Decimal(1))],
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=[
                    "performance",
                    "hall_section",
                    "row",
                    "seat"
                ],
                name="unique_performance_ticket",
            ),
            models.CheckConstraint(
                condition=Q(price__gte=1, row__gte=1, seat__gte=1),
                name="price_row_seat_gte_1",
            )
        ]
        ordering = [
            "-reservation__created_at",
            "reservation_id",
        ]

    @staticmethod
    def validate_ticket(row, seat, hall_section, error_to_raise) -> None:
        if row is None or seat is None:
            return
        for ticket_attr_value, ticket_attr_name, hall_section_attr_name in [
            (row, "row", "rows"),
            (seat, "seat", "seats_in_row"),
        ]:
            max_value = getattr(hall_section, hall_section_attr_name)
            if not (1 <= ticket_attr_value <= max_value):
                raise error_to_raise(
                    {
                        ticket_attr_name: f"{ticket_attr_name} "
                        f"number must be in available range: "
                        f"(1, {hall_section_attr_name}): "
                        f"(1, {max_value})"
                    }
                )

    def validate_hall_section(self) -> None:
        if not all((self.performance_id, self.hall_section_id)):
            return
        if (
            self.hall_section.theatre_hall_id
            != self.performance.theatre_hall_id
        ):
            raise ValidationError(
                {
                    "hall_section": (
                        f"The selected hall section belongs to "
                        "a different theatre hall: " 
                        f"{self.hall_section.theatre_hall.name}"
                    )
                }
            )

    def validate_performance_status(self) -> None:
        if not self.performance_id:
            return
        if self.performance.status == PerformanceStatus.CANCELED:
            raise ValidationError(
                {
                    "performance": (
                        "Cannot create or modify ticket assignments "
                        "for a canceled performance."
                    )
                }
            )

    def validate_performance_show_time(self) -> None:
        if not self.performance_id:
            return
        if self.performance.has_started:
            raise ValidationError(
                {
                    "performance": (
                        "Cannot create or modify tickets "
                        "for a performance that has already started."
                    )
                }
            )

    def set_price(self) -> None:
        if not all((self.performance_id, self.hall_section_id)):
            return
        try:
            section_price = (
                self.hall_section.performance_prices.get(
                    performance_id=self.performance_id
                )
            )
        except PerformanceSectionPrice.DoesNotExist:
            raise ValidationError(
                message="The price has not been set for this hall section."
            )

        self.price = section_price.price

    def clean(self) -> None:
        super().clean()
        self.validate_hall_section()
        self.validate_performance_status()
        self.validate_performance_show_time()

        if not self.hall_section_id:
            return

        self.validate_ticket(
            self.row,
            self.seat,
            self.hall_section,
            ValidationError
        )

    def save(self, *args, **kwargs) -> None:
        if self._state.adding:
            self.set_price()

        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        show_time = timezone.localtime(self.performance.show_time)
        return (
            f"{self.performance.production.title} - "
            f"{self.hall_section.theatre_hall.name} - "
            f"{self.hall_section.name} - "
            f"Row: {self.row} - "
            f"Seat: {self.seat} - "
            f"{show_time:%Y-%m-%d %H:%M} - "
            f"{self.price} UAH"
        )
