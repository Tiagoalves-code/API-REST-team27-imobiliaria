from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('imoveis', '0002_corrige_status'),
    ]

    operations = [
        migrations.AddConstraint(
            model_name='imovel',
            constraint=models.CheckConstraint(condition=models.Q(('preco__gt', 0)), name='imovel_preco_maior_que_zero', violation_error_message='O preço deve ser maior que zero.'),
        ),
        migrations.AddConstraint(
            model_name='imovel',
            constraint=models.CheckConstraint(condition=models.Q(('area_m2__gt', 0)), name='imovel_area_maior_que_zero', violation_error_message='A área em m² deve ser maior que zero.'),
        ),
        migrations.AddConstraint(
            model_name='imovel',
            constraint=models.CheckConstraint(condition=models.Q(('quartos__gte', 0)), name='imovel_quartos_nao_negativo', violation_error_message='A quantidade de quartos não pode ser negativa.'),
        ),
    ]
