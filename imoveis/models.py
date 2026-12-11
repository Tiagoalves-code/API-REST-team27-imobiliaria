from django.db import models


class Bairro(models.Model):
    nome = models.CharField(max_length=100, unique=True)
    cidade = models.CharField(max_length=100)
    zona = models.CharField(max_length=50)
    ativo = models.BooleanField(default=True)
        class Meta:
        ordering = ["nome", "id"]

    class Status(models.TextChoices): # Definindo uma classe interna Status que herda de models.TextChoices para criar opções de escolha para o status do imóvel.
        DISPONIVEL = 'disponivel', 'Disponível'
        NEGOCIANDO = 'negociando', 'Negociando'
        FECHADO = 'fechado', 'Fechado'

    def __str__(self):
        return f"{self.nome} - {self.cidade}"


class Corretor(models.Model):
    nome = models.CharField(max_length=150)
    creci = models.CharField(max_length=30, unique=True)
    telefone = models.CharField(max_length=20)
    comissao_percentual = models.DecimalField(max_digits=5, decimal_places=2)
    ativo = models.BooleanField(default=True)

    class Meta:
        ordering = ["nome", "id"]
        verbose_name = "Corretor"
        verbose_name_plural = "Corretores"

    def __str__(self):
        return f"{self.nome} ({self.creci})"


class Imovel(models.Model):
    class Tipo(models.TextChoices):
        CASA = "casa", "Casa"
        APARTAMENTO = "apartamento", "Apartamento"
        TERRENO = "terreno", "Terreno"

    class Finalidade(models.TextChoices):
        VENDA = "venda", "Venda"
        ALUGUEL = "aluguel", "Aluguel"

    class Status(models.TextChoices):
        DISPONIVEL = "disponivel", "Disponível"
        NEGOCIANDO = "negociando", "Negociando"
        FECHADO = "fechado", "Fechado"

    bairro = models.ForeignKey(
        Bairro,
        on_delete=models.PROTECT,
        related_name="imoveis",
    )
    titulo = models.CharField(max_length=150)
    tipo = models.CharField(max_length=20, choices=Tipo.choices)
    finalidade = models.CharField(max_length=20, choices=Finalidade.choices)
    preco = models.DecimalField(max_digits=12, decimal_places=2)
    quartos = models.IntegerField()
    area_m2 = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DISPONIVEL,
    )
    criado_em = models.DateTimeField(auto_now_add=True)


    class Meta: # Definindo a classe Meta para fornecer metadados adicionais sobre o modelo Imovel.
        verbose_name = 'Imóvel'
        verbose_name_plural = 'Imóveis'
        ordering = ['-criado_em', 'id']
        constraints = [  # Regras garantidas também no banco de dados e no admin.
            models.CheckConstraint(
                condition=models.Q(preco__gt=0),
                name='imovel_preco_maior_que_zero',
                violation_error_message='O preço deve ser maior que zero.',
            ),
            models.CheckConstraint(
                condition=models.Q(area_m2__gt=0),
                name='imovel_area_maior_que_zero',
                violation_error_message='A área em m² deve ser maior que zero.',
            ),
            models.CheckConstraint(
                condition=models.Q(quartos__gte=0),
                name='imovel_quartos_nao_negativo',
                violation_error_message='A quantidade de quartos não pode ser negativa.',
            ),
        ]

    def __str__(self):
        return f"{self.titulo} ({self.get_tipo_display()} - {self.get_status_display()})"


class Visita(models.Model):
    class Situacao(models.TextChoices):
        AGENDADA = "agendada", "Agendada"
        REALIZADA = "realizada", "Realizada"
        CANCELADA = "cancelada", "Cancelada"

    imovel = models.ForeignKey(
        Imovel,
        on_delete=models.CASCADE,
        related_name="visitas",
    )
    corretor = models.ForeignKey(
        Corretor,
        on_delete=models.PROTECT,
        related_name="visitas",
    )
    codigo_visita = models.CharField(max_length=30, unique=True)
    nome_cliente = models.CharField(max_length=150)
    data_visita = models.DateField()
    valor_proposta = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
    )
    situacao = models.CharField(
        max_length=20,
        choices=Situacao.choices,
        default=Situacao.AGENDADA,
    )

    class Meta:
        ordering = ["-data_visita", "id"]
        verbose_name = "Visita"
        verbose_name_plural = "Visitas"

    def __str__(self):
        return f"{self.codigo_visita} - {self.imovel.titulo} ({self.data_visita})"
