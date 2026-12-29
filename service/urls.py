from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from catalog.views import CategoryViewSet, DrinkViewSet, EventViewSet, health

router = DefaultRouter()
router.register("categories", CategoryViewSet, basename="category")
router.register("drinks", DrinkViewSet, basename="drink")
router.register("events", EventViewSet, basename="event")

urlpatterns = [
    path("", health),
    path("api/token/", TokenObtainPairView.as_view(), name="token"),
    path("api/token/refresh/", TokenRefreshView.as_view(), name="refresh"),
    path("api/", include(router.urls)),
    path("drinks", DrinkViewSet.as_view({"get": "list"})),
    path("whurl", EventViewSet.as_view({"post": "create"})),
    path("whurl/", EventViewSet.as_view({"post": "create"})),
]
