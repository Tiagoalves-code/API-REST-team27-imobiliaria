
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Bairro, Imovel


class ImovelAPITests(APITestCase):

    def setUp(self):
        self.url_lista = "/api/imoveis/"

        self.bairro = Bairro.objects.create(
            nome="Centro",
            cidade="Colinas",
            zona="Central",
            ativo=True,
        )

        self.imovel_valido = {
            "bairro": self.bairro.id,
            "titulo": "Casa Teste",
            "tipo": "casa",
            "finalidade": "venda",
            "preco": "350000.00",
            "quartos": 3,
            "area_m2": "120.00",
        }

    def test_criar_e_listar_imovel(self):
        resp = self.client.post(
            self.url_lista,
            self.imovel_valido,
            format="json",
        )

        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Imovel.objects.count(), 1)
        self.assertEqual(resp.data["status"], Imovel.Status.DISPONIVEL)

        resp_list = self.client.get(self.url_lista)

        self.assertEqual(resp_list.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resp_list.data), 1)

    def test_filtros_listagem(self):
        Imovel.objects.create(
            bairro=self.bairro,
            titulo="Casa Ampla",
            tipo=Imovel.Tipo.CASA,
            finalidade=Imovel.Finalidade.VENDA,
            preco="400000.00",
            quartos=3,
            area_m2="150.00",
        )

        Imovel.objects.create(
            bairro=self.bairro,
            titulo="Kitnet Centro",
            tipo=Imovel.Tipo.APARTAMENTO,
            finalidade=Imovel.Finalidade.ALUGUEL,
            preco="1200.00",
            quartos=1,
            area_m2="35.00",
        )

        resp = self.client.get(
            f"{self.url_lista}?tipo=casa&finalidade=venda&quartos_min=2"
        )

        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resp.data), 1)
        self.assertEqual(resp.data[0]["titulo"], "Casa Ampla")

    def test_filtro_por_bairro(self):
        outro_bairro = Bairro.objects.create(
            nome="Renascença",
            cidade="São Luís",
            zona="Norte",
            ativo=True,
        )

        Imovel.objects.create(
            titulo="Casa no Centro",
            tipo=Imovel.Tipo.CASA,
            finalidade=Imovel.Finalidade.VENDA,
            preco="380000.00",
            quartos=3,
            area_m2="140.00",
            bairro=self.bairro,
        )

        Imovel.objects.create(
            titulo="Apartamento Renascença",
            tipo=Imovel.Tipo.APARTAMENTO,
            finalidade=Imovel.Finalidade.VENDA,
            preco="520000.00",
            quartos=2,
            area_m2="85.00",
            bairro=outro_bairro,
        )

        resp = self.client.get(
            f"{self.url_lista}?bairro={self.bairro.id}"
        )

        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resp.data), 1)
        self.assertEqual(resp.data[0]["titulo"], "Casa no Centro")

    def test_atualizar_parcial_e_deletar_imovel(self):
        imovel = Imovel.objects.create(
            bairro=self.bairro,
            titulo="Apartamento Praia",
            tipo=Imovel.Tipo.APARTAMENTO,
            finalidade=Imovel.Finalidade.VENDA,
            preco="500000.00",
            quartos=2,
            area_m2="80.00",
        )

        url_detalhe = f"/api/imoveis/{imovel.id}/"

        resp_patch = self.client.patch(
            url_detalhe,
            {"status": "negociando", "preco": "485000.00"},
            format="json",
        )

        self.assertEqual(resp_patch.status_code, status.HTTP_200_OK)
        self.assertEqual(resp_patch.data["status"], "negociando")

        resp_delete = self.client.delete(url_detalhe)

        self.assertEqual(
            resp_delete.status_code,
            status.HTTP_204_NO_CONTENT,
        )
        self.assertEqual(Imovel.objects.count(), 0)

    def test_criar_imovel_dados_invalidos_retorna_400(self):
        dados_invalidos = {
            "bairro": self.bairro.id,
            "titulo": "Imóvel Inválido",
            "tipo": "chacara",
            "finalidade": "venda",
            "preco": "-50.00",
            "quartos": -2,
            "area_m2": "0.00",
        }

        resp = self.client.post(
            self.url_lista,
            dados_invalidos,
            format="json",
        )

        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("tipo", resp.data)
        self.assertIn("preco", resp.data)
        self.assertIn("quartos", resp.data)
        self.assertIn("area_m2", resp.data)

    def test_criar_imovel_bairro_inexistente_retorna_400(self):
        dados = {
            "bairro": 99999,
            "titulo": "Casa Invalida",
            "tipo": "casa",
            "finalidade": "venda",
            "preco": "350000.00",
            "quartos": 3,
            "area_m2": "120.00",
        }

        resp = self.client.post(
            self.url_lista,
            dados,
            format="json",
        )

        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("bairro", resp.data)

    def test_imovel_inexistente_retorna_404(self):
        url_inexistente = "/api/imoveis/99999/"

        self.assertEqual(
            self.client.get(url_inexistente).status_code,
            status.HTTP_404_NOT_FOUND,
        )

        self.assertEqual(
            self.client.patch(
                url_inexistente,
                {"preco": "100.00"},
                format="json",
            ).status_code,
            status.HTTP_404_NOT_FOUND,
        )

        self.assertEqual(
            self.client.delete(url_inexistente).status_code,
            status.HTTP_404_NOT_FOUND,
        )

        self.assertEqual(
            self.client.post(
                f"{url_inexistente}fechar_negocio/"
            ).status_code,
            status.HTTP_404_NOT_FOUND,
        )

    def test_metodo_nao_permitido_retorna_405(self):
        resp_delete = self.client.delete("/api/imoveis/resumo/")

        self.assertEqual(
            resp_delete.status_code,
            status.HTTP_405_METHOD_NOT_ALLOWED,
        )

        resp_post = self.client.post(
            "/api/imoveis/resumo/",
            {},
            format="json",
        )

        self.assertEqual(
            resp_post.status_code,
            status.HTTP_405_METHOD_NOT_ALLOWED,
        )

    def test_fechar_negocio_sucesso_e_conflito_409(self):
        imovel = Imovel.objects.create(
            bairro=self.bairro,
            titulo="Terreno Comercial",
            tipo=Imovel.Tipo.TERRENO,
            finalidade=Imovel.Finalidade.VENDA,
            preco="250000.00",
            quartos=0,
            area_m2="300.00",
        )

        url_acao = f"/api/imoveis/{imovel.id}/fechar_negocio/"

        resp_ok = self.client.post(url_acao)

        self.assertEqual(resp_ok.status_code, status.HTTP_200_OK)
        self.assertEqual(resp_ok.data["status"], Imovel.Status.FECHADO)

        resp_conflito = self.client.post(url_acao)

        self.assertEqual(
            resp_conflito.status_code,
            status.HTTP_409_CONFLICT,
        )
        self.assertEqual(
            resp_conflito.data["detail"],
            "O imóvel já está fechado.",
        )

        resp_filtro = self.client.get(
            f"{self.url_lista}?bairro={self.bairro.id}"
        )

        self.assertEqual(resp_filtro.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resp_filtro.data), 1)

    def test_resumo_imoveis(self):
        Imovel.objects.create(
            bairro=self.bairro,
            titulo="Casa 1",
            tipo=Imovel.Tipo.CASA,
            finalidade=Imovel.Finalidade.VENDA,
            preco="300000.00",
            quartos=2,
            area_m2="90.00",
            status=Imovel.Status.DISPONIVEL,
        )

        Imovel.objects.create(
            bairro=self.bairro,
            titulo="Casa 2",
            tipo=Imovel.Tipo.CASA,
            finalidade=Imovel.Finalidade.VENDA,
            preco="400000.00",
            quartos=3,
            area_m2="110.00",
            status=Imovel.Status.FECHADO,
        )

        resp = self.client.get("/api/imoveis/resumo/")

        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.data["total_imoveis"], 2)
        self.assertEqual(resp.data["por_status"]["disponivel"], 1)
        self.assertEqual(resp.data["por_status"]["fechado"], 1)

