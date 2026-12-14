
from rest_framework import serializers
from .models import Imovel, Bairro, Corretor, Visita


class BairroSerializer(serializers.ModelSerializer):
    class Meta:
        model = Bairro
        fields = [
            "id",
            "nome",
            "cidade",
            "zona",
            "ativo",
        ]
        read_only_fields = ["id"]


class CorretorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Corretor
        fields = [
            "id",
            "nome",
            "creci",
            "telefone",
            "comissao_percentual",
            "ativo",
        ]
        read_only_fields = ["id"]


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
            raise serializers.ValidationError(
                "O preço deve ser maior que zero."
            )
        return value

    def validate_area_m2(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                "A área em m² deve ser maior que zero."
            )
        return value

    def validate_quartos(self, value):
        if value < 0:
            raise serializers.ValidationError(
                "A quantidade de quartos não pode ser negativa."
            )
        return value



class VisitaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Visita
        fields = [
            "id",
            "imovel",
            "corretor",
            "codigo_visita",
            "nome_cliente",
            "data_visita",
            "valor_proposta",
            "situacao",
        ]
        read_only_fields = ["id"]


