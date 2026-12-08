from rest_framework import serializers
from .models import Imovel


class ImovelSerializer(serializers.ModelSerializer):
    class Meta:
        model = Imovel
        fields = [
            "id",
            "titulo",
            "tipo",
            "finalidade",
            "preco",
            "quartos",
            "area_m2",
            "status",
            "criado_em",
            "bairro",
        ]
        read_only_fields = ["id", "criado_em"]

    def validate_preco(self, value):
        if value <= 0:
            raise serializers.ValidationError("O preço deve ser maior que zero.")
        return value

    def validate_area_m2(self, value):
        if value <= 0:
            raise serializers.ValidationError("A área em m² deve ser maior que zero.")
        return value

    def validate_quartos(self, value):
        if value < 0:
            raise serializers.ValidationError("A quantidade de quartos não pode ser negativa.")
        return value
