from django.db import models
from django.core.validators import FileExtensionValidator
from solo.models import SingletonModel

class Bot_user(models.Model):
    user_id = models.BigIntegerField(null=True)
    name = models.CharField(null=True, blank=True, max_length=256, default='', verbose_name='Имя')
    username = models.CharField(null=True, blank=True, max_length=256, verbose_name='username')
    firstname = models.CharField(null=True, blank=True, max_length=256, verbose_name='Никнейм')
    phone = models.CharField(null=True, blank=True, max_length=16, default='', verbose_name='Телефон')
    LANG_CHOICES = [
        (0, 'uz'),
        (1, 'ru'),
    ]
    birthday = models.CharField(null=True, blank=True, max_length=10, verbose_name='День рождения')
    birthday_date = models.DateField(null=True, blank=True, verbose_name='Дата рождения')
    lang = models.IntegerField(null=True, blank=True, choices=LANG_CHOICES, default=0, verbose_name='Язык')
    date = models.DateTimeField(db_index=True, null=True, auto_now_add=True, blank=True, verbose_name='Дата регистрации')
    barcode = models.CharField(null=True, blank=True, max_length=256, verbose_name='Штрих-код')
    barcode_image = models.FileField(null=True, blank=True, upload_to="bot/barcode/", verbose_name='Изображение штрих-кода')

    def __str__(self) -> str:
        try:
            return self.name + ' ' + str(self.phone)
        except:
            return super().__str__()

    class Meta:
        verbose_name = "Пользователь бота"
        verbose_name_plural = "Пользователи бота"
    
class Message(models.Model):
    bot_users = models.ManyToManyField('bot.Bot_user', blank=True, related_name='bot_users_list', verbose_name='Пользователи бота')
    text = models.TextField(null=True, blank=False, max_length=1024, verbose_name='Текст')
    photo = models.FileField(null=True, blank=True, upload_to="message/photo/", verbose_name='Фото',
        validators=[FileExtensionValidator(allowed_extensions=['jpg','jpeg','png','bmp','gif'])]
    )
    video = models.FileField(
        null=True, blank=True, upload_to="message/video/", verbose_name='Видео',
        validators=[FileExtensionValidator(allowed_extensions=['MOV','avi','mp4','webm','mkv'])]
        )
    file = models.FileField(null=True, blank=True, upload_to="message/file/", verbose_name='Файл')
    is_sent = models.BooleanField(default=False)
    date = models.DateTimeField(db_index=True, null=True, auto_now_add=True, blank=True, verbose_name='Дата')

    class Meta:
        verbose_name = "Сообщение"
        verbose_name_plural = "Сообщения"


class Purchase(models.Model):
    bot_user = models.ForeignKey('bot.Bot_user', on_delete=models.CASCADE, related_name='purchases', verbose_name='Пользователь бота')
    purchase_date = models.DateTimeField(auto_now_add=True, verbose_name='Дата покупки')
    is_bonus_applied = models.BooleanField(default=False, verbose_name='Бонус применен')


class PurchaseAmountForBonus(SingletonModel):
    amount = models.IntegerField(default=7, verbose_name='Количество покупок для бонуса')

    class Meta:
        verbose_name = "Количество покупок для бонуса"
        verbose_name_plural = "Количество покупок для бонуса"

    def __str__(self):
        return f'Количество покупок для бонуса: {self.amount}'