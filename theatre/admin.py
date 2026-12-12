from django import forms
from django.utils import timezone

from django.contrib import admin

from theatre.models import (
    TheatreHall,
    HallSection,
    Genre,
    Production,
    Role,
    Author,
    Actor,
    Performance,
    PerformanceCast,
    PerformanceStatus,
    PerformanceSectionPrice,
    Reservation,
    Ticket
)

admin.site.register(TheatreHall)
admin.site.register(HallSection)
admin.site.register(Genre)
admin.site.register(Production)
admin.site.register(Role)
admin.site.register(Author)
admin.site.register(Actor)
admin.site.register(Performance)
admin.site.register(Reservation)


@admin.register(PerformanceCast)
class PerformanceCastAdmin(admin.ModelAdmin):
    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "performance":
            queryset = (
                Performance.objects
                .filter(show_time__gt=timezone.now())
                .exclude(status=PerformanceStatus.CANCELED)
            )
            kwargs["queryset"] = queryset

        return super().formfield_for_foreignkey(db_field, request, **kwargs)

    def get_readonly_fields(self, request, obj=None):
        if obj is not None:
            if (
                obj.performance.has_started
                or obj.performance.status == PerformanceStatus.CANCELED
            ):
                return ("performance", "role", "actor")

        return super().get_readonly_fields(request, obj)


@admin.register(PerformanceSectionPrice)
class PerformanceSectionPriceAdmin(admin.ModelAdmin):
    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "performance":
            queryset = (
                Performance.objects
                .filter(show_time__gt=timezone.now())
                .exclude(status=PerformanceStatus.CANCELED)
            )
            kwargs["queryset"] = queryset

        return super().formfield_for_foreignkey(db_field, request, **kwargs)

    def get_readonly_fields(self, request, obj=None):
        if obj is not None:
            if (
                obj.performance.has_started
                or obj.performance.status == PerformanceStatus.CANCELED
            ):
                return ("performance", "hall_section", "price")

        return super().get_readonly_fields(request, obj)



class TicketForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = (
            "performance",
            "hall_section",
            "reservation",
            "row",
            "seat",
        )

    def clean(self):
        cleaned_data = super().clean()
        performance = cleaned_data.get("performance")
        hall_section = cleaned_data.get("hall_section")
        if not all((performance, hall_section)):
            return cleaned_data
        if not PerformanceSectionPrice.objects.filter(
                performance=performance,
                hall_section=hall_section,).exists():
            raise forms.ValidationError(
                message="The price has not been set for this hall section."
            )
        return cleaned_data




@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    form = TicketForm

    def has_change_permission(self, request, obj=None):
        if obj is not None:
            return False
        return super().has_change_permission(request, obj)

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "performance":
            queryset = (
                Performance.objects
                .filter(show_time__gt=timezone.now())
                .exclude(status=PerformanceStatus.CANCELED)
            )
            kwargs["queryset"] = queryset

        return super().formfield_for_foreignkey(db_field, request, **kwargs)

    def get_readonly_fields(self, request, obj=None):
        if obj is not None:
            return (
                "performance",
                "hall_section",
                "reservation",
                "row",
                "seat",
                "price",
            )

        return ("price",)
