from django.urls import path, include
from rest_framework import routers

from theatre.views import (
    TheatreHallViewSet, ActorViewSet, ProductionViewSet, PerformanceViewSet
)


router = routers.DefaultRouter()
router.register("halls", TheatreHallViewSet)
router.register("actors", ActorViewSet)
router.register("productions", ProductionViewSet)
router.register("performances", PerformanceViewSet)

urlpatterns = [path("", include(router.urls))]

app_name = "theatre"
