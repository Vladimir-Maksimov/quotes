from django.db import models
from django.core.exceptions import ValidationError


class QuoteSource(models.Model):
    SOURCE_TYPES = [
        ('movie', 'Фильм'),
        ('book', 'Книга'),
    ]

    title = models.CharField(max_length=200, verbose_name="Название")
    source_type = models.CharField(max_length=10, choices=SOURCE_TYPES, verbose_name="Тип")
    year = models.PositiveIntegerField(blank=True, null=True, verbose_name="Год")

    class Meta:
        unique_together = ['title', 'source_type']
        verbose_name = "Источник цитаты"
        verbose_name_plural = "Источники цитат"

    def __str__(self):
        return f"{self.get_source_type_display()}: {self.title}"


class Quote(models.Model):
    text = models.TextField(verbose_name="Текст цитаты")
    source = models.ForeignKey(QuoteSource, on_delete=models.CASCADE, verbose_name="Источник")
    weight = models.PositiveIntegerField(default=1, verbose_name="Вес")
    created_at = models.DateTimeField(auto_now_add=True)
    views = models.PositiveIntegerField(default=0, verbose_name="Просмотры")
    likes = models.PositiveIntegerField(default=0, verbose_name="Лайки")
    dislikes = models.PositiveIntegerField(default=0, verbose_name="Дизлайки")

    class Meta:
        verbose_name = "Цитата"
        verbose_name_plural = "Цитаты"

    def __str__(self):
        return f"{self.text[:50]}..."

    def clean(self):
        # Проверка, что из одного источника не больше 3 цитат
        if self.pk is None:  # Новая запись
            quote_count = Quote.objects.filter(source=self.source).count()
            if quote_count >= 3:
                raise ValidationError(f"Из источника '{self.source}' уже есть 3 цитаты. Максимум 3 цитаты на источник.")

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)

    def like(self):
        self.likes += 1
        self.save()

    def dislike(self):
        self.dislikes += 1
        self.save()

    def increment_views(self):
        self.views += 1
        self.save()

    @property
    def rating(self):
        return self.likes - self.dislikes