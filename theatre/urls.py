from django.urls import path, include
from rest_framework import routers

from theatre.views import (
    TheatreHallViewSet, ActorViewSet, ProductionViewSet
)


router = routers.DefaultRouter()
router.register("halls", TheatreHallViewSet)
router.register("actors", ActorViewSet)
router.register("productions", ProductionViewSet)

urlpatterns = [path("", include(router.urls))]

app_name = "theatre"
