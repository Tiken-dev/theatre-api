from django.core.validators import MinValueValidator
from django.db import models


class TheatreHall(models.Model):
    name = models.CharField(max_length=255, unique=True)

    def __str__(self):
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

    def __str__(self):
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
