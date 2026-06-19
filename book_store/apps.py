from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _


class BookStoreConfig(AppConfig):
    name = 'book_store'
    verbose_name = _('Книжный магазин')
