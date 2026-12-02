from django.contrib import admin

from theatre.models import (
    TheatreHall,
    HallSection,
    Genre,
    Production,
    Role, Author,
)

admin.site.register(TheatreHall)
admin.site.register(HallSection)
admin.site.register(Genre)
admin.site.register(Production)
admin.site.register(Role)
admin.site.register(Author)
