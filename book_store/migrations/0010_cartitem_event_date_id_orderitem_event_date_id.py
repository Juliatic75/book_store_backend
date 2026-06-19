from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('book_store', '0009_order_orderitem'),
    ]

    operations = [
        migrations.AddField(
            model_name='cartitem',
            name='event_date_id',
            field=models.PositiveIntegerField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='orderitem',
            name='event_date_id',
            field=models.PositiveIntegerField(blank=True, null=True),
        ),
        migrations.AlterUniqueTogether(
            name='cartitem',
            unique_together=set(),
        ),
        migrations.AddConstraint(
            model_name='cartitem',
            constraint=models.UniqueConstraint(
                condition=models.Q(('event_date_id__isnull', True)),
                fields=('cart', 'item_type', 'item_id'),
                name='unique_cart_book_item',
            ),
        ),
        migrations.AddConstraint(
            model_name='cartitem',
            constraint=models.UniqueConstraint(
                condition=models.Q(('event_date_id__isnull', False)),
                fields=('cart', 'item_type', 'event_date_id'),
                name='unique_cart_event_date',
            ),
        ),
    ]
