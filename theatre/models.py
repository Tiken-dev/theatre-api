from django.core.validators import MinValueValidator
from django.db import models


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
        return self.name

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
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(
                fields=["production", "name"],
                name="unique_production_role",
            )
        ]
