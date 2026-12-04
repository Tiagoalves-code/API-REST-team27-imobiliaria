from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import ImovelViewSet, resumo_imoveis

router = DefaultRouter()
router.register(r"imoveis", ImovelViewSet, basename="imovel")

urlpatterns = [
    path("imoveis/resumo/", resumo_imoveis, name="imovel-resumo"),
    path("", include(router.urls)),
]
