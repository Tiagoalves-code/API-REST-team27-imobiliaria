
from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import (
    ImovelViewSet,
    BairroViewSet,
    CorretorViewSet,
    VisitaViewSet,
    resumo_imoveis,
)

router = DefaultRouter()
router.register(r"imoveis", ImovelViewSet, basename="imovel")
router.register(r"bairros", BairroViewSet, basename="bairro")
router.register(r"corretores", CorretorViewSet, basename="corretor")
router.register(r"visitas", VisitaViewSet, basename="visita")

urlpatterns = [
    path("imoveis/resumo/", resumo_imoveis, name="imovel-resumo"),
    path("", include(router.urls)),
]

