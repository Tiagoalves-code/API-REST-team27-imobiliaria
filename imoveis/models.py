from django.db import models  #Importando o módulo models do Django para criar modelos de banco de dados.    

class Imovel(models.Model): # Definindo a classe Imovel que herda de models.Model, representando um modelo de banco de dados para imóveis.
    
    class Tipo(models.TextChoices): #  Definindo uma classe interna Tipo que herda de models.TextChoices para criar opções de escolha para o tipo de imóvel.
        CASA = 'casa', 'Casa'
        APARTAMENTO = 'apartamento', 'Apartamento'
        TERRENO = 'terreno', 'Terreno'

    class Finalidade(models.TextChoices): # Definindo uma classe interna Finalidade que herda de models.TextChoices para criar opções de escolha para a finalidade do imóvel.
        VENDA = 'venda', 'Venda'
        ALUGUEL = 'aluguel', 'Aluguel'

    class Status(models.TextChoices): # Definindo uma classe interna Status que herda de models.TextChoices para criar opções de escolha para o status do imóvel.
        DISPONIVEL = 'disponivel', 'Disponível'
        NEGOCIANDO = 'negociando', 'Negociando'
        FECHADO = 'fechado', 'Fechado'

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
        return f"{self.titulo} ({self.get_tipo_display()} - {self.get_status_display()})" #  Definindo o método __str__ para retornar uma representação legível do objeto Imovel, incluindo o título, tipo e status do imóvel.

    

