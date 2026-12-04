from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('imoveis', '0001_initial'),
    ]

    operations = [
        migrations.AlterField(
            model_name='imovel',
            name='status',
            field=models.CharField(choices=[('disponivel', 'Disponível'), ('negociando', 'Negociando'), ('fechado', 'Fechado')], default='disponivel', max_length=20),
        ),
    ]
