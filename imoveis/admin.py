from django.contrib import admin
from .models import Imovel, Bairro, Corretor, Visita


@admin.register(Imovel)
class ImovelAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "titulo",
        "bairro",
        "tipo",
        "finalidade",
        "preco",
        "quartos",
        "area_m2",
        "status",
        "criado_em",
    )
    list_filter = ("tipo", "finalidade", "status", "bairro", "criado_em")
    search_fields = ("titulo", "bairro__nome")


@admin.register(Bairro)
class BairroAdmin(admin.ModelAdmin):
    list_display = ("id", "nome", "cidade", "zona", "ativo")
    list_filter = ("cidade", "zona", "ativo")
    search_fields = ("nome", "cidade")


@admin.register(Corretor)
class CorretorAdmin(admin.ModelAdmin):
    list_display = ("id", "nome", "creci", "telefone", "comissao_percentual", "ativo")
    list_filter = ("ativo",)
    search_fields = ("nome", "creci", "telefone")


@admin.register(Visita)
class VisitaAdmin(admin.ModelAdmin):
    list_display = ("id", "codigo_visita", "imovel", "corretor", "data_visita", "situacao")
    list_filter = ("situacao", "data_visita")
    search_fields = (
        "codigo_visita",
        "nome_cliente",
        "imovel__titulo",
        "corretor__nome",
    )