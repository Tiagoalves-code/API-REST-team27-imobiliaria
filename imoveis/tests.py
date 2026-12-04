from rest_framework import status
from rest_framework.test import APITestCase
from .models import Imovel


class ImovelAPITests(APITestCase):
    def test_criar_e_listar_imovel(self):
        url = "/api/imoveis/"
        dados = {
            "titulo": "Casa Teste",
            "tipo": "casa",
            "finalidade": "venda",
            "preco": "350000.00",
            "quartos": 3,
            "area_m2": "120.00",
        }
        resp = self.client.post(url, dados, format="json")
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Imovel.objects.count(), 1)

    def test_resumo_imoveis(self):
        resp = self.client.get("/api/imoveis/resumo/")
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
