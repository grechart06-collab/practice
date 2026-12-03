from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0002_contactmessage_мероприятие_capacity_and_more'),
    ]

    operations = [
        migrations.RenameModel(
            old_name='Мероприятие',
            new_name='Event',
        ),
    ]
