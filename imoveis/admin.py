from django.contrib import admin
from .models import Imovel


@admin.register(Imovel)
class ImovelAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "titulo",
        "tipo",
        "finalidade",
        "preco",
        "quartos",
        "area_m2",
        "status",
        "criado_em",
    )
    list_filter = ("tipo", "finalidade", "status", "criado_em")
    search_fields = ("titulo",)
