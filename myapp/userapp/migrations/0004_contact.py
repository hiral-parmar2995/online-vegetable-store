from django.db import migrations, models
class Migration(migrations.Migration):

    dependencies = [
        ('userapp', '0003_alter_orders_addr_alter_orders_fname_and_more'),
    ]

    operations = [
        migrations.CreateModel(
            name='Contact',
            fields=[
                ('id', models.AutoField(primary_key=True, serialize=False)),
                ('name', models.CharField(max_length=100)),
                ('email', models.EmailField()),
                ('sub', models.CharField(max_length=100)),
                ('mess', models.TextField()),
            ],
        ),
    ]
