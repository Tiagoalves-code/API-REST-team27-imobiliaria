
from django.db.models import Count
from django.db.models.deletion import ProtectedError

from rest_framework import status, viewsets
from rest_framework.decorators import action, api_view
from rest_framework.response import Response

from .models import Imovel, Bairro, Corretor, Visita
from .serializers import (
    ImovelSerializer,
    BairroSerializer,
    CorretorSerializer,
    VisitaSerializer,
)


class BairroViewSet(viewsets.ModelViewSet):
    queryset = Bairro.objects.all()
    serializer_class = BairroSerializer

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response(
                {
                    "detail": "Não é possível excluir este bairro, pois existem imóveis vinculados a ele."
                },
                status=status.HTTP_409_CONFLICT,
            )


class CorretorViewSet(viewsets.ModelViewSet):
    queryset = Corretor.objects.all()
    serializer_class = CorretorSerializer

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response(
                {
                    "detail": "Não é possível excluir este corretor, pois existem visitas vinculadas a ele."
                },
                status=status.HTTP_409_CONFLICT,
            )


class ImovelViewSet(viewsets.ModelViewSet):
    serializer_class = ImovelSerializer

    def get_queryset(self):
        queryset = Imovel.objects.all()

        tipo = self.request.query_params.get("tipo")
        finalidade = self.request.query_params.get("finalidade")
        quartos_min = self.request.query_params.get("quartos_min")
        bairro = self.request.query_params.get("bairro")

        if tipo:
            queryset = queryset.filter(tipo=tipo)

        if finalidade:
            queryset = queryset.filter(finalidade=finalidade)

        if quartos_min:
            try:
                queryset = queryset.filter(
                    quartos__gte=int(quartos_min)
                )
            except ValueError:
                pass

        if bairro:
            try:
                queryset = queryset.filter(bairro_id=int(bairro))
            except ValueError:
                pass

        return queryset

    @action(detail=True, methods=["post"])
    def fechar_negocio(self, request, pk=None):
        imovel = self.get_object()

        if imovel.status == Imovel.Status.FECHADO:
            return Response(
                {"detail": "O imóvel já está fechado."},
                status=status.HTTP_409_CONFLICT,
            )

        imovel.status = Imovel.Status.FECHADO
        imovel.save(update_fields=["status"])

        serializer = self.get_serializer(imovel)

        return Response(
            serializer.data,
            status=status.HTTP_200_OK,
        )


class VisitaViewSet(viewsets.ModelViewSet):
    queryset = Visita.objects.all()
    serializer_class = VisitaSerializer


@api_view(["GET"])
def resumo_imoveis(request):
    por_status = dict(
        Imovel.objects.values_list("status")
        .annotate(total=Count("id"))
        .values_list("status", "total")
    )

    return Response(
        {
            "total_imoveis": Imovel.objects.count(),
            "por_status": por_status,
        },
        status=status.HTTP_200_OK,
    )
