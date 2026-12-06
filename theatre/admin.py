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
)

admin.site.register(TheatreHall)
admin.site.register(HallSection)
admin.site.register(Genre)
admin.site.register(Production)
admin.site.register(Role)
admin.site.register(Author)
admin.site.register(Actor)
admin.site.register(Performance)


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
