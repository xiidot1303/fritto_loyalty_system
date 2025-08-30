from django.contrib import admin
from bot.models import *
from django.utils.html import format_html
from django.urls import reverse
from django.http import HttpResponseRedirect
from django.contrib import messages
from solo.admin import SingletonModelAdmin
from rangefilter.filters import DateRangeFilter
from django.db.models import Count


class PurchaseInline(admin.TabularInline):
    model = Purchase
    extra = 0
    fields = ['purchase_date', 'is_bonus_applied']
    readonly_fields = ['purchase_date']

class Bot_userAdmin(admin.ModelAdmin):
    inlines = [PurchaseInline]
    list_display = ['name', 'barcode', 'phone', 'birthday_date', 'purchase_count_with_plus', 'bonus_status_with_button', 'edit_button']
    search_fields = ['name', 'username', 'phone', 'barcode']
    list_filter = ['date']
    list_display_links = None
    list_filter = (('birthday_date', DateRangeFilter),)

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.annotate(purchase_count=Count("purchases"))

    def get_urls(self):
        from django.urls import path
        urls = super().get_urls()
        custom_urls = [
            path('add_purchase/<int:user_id>/', self.admin_site.admin_view(self.add_purchase), name='bot_user_add_purchase'),
            path('apply_bonus/<int:user_id>/', self.admin_site.admin_view(self.apply_bonus), name='bot_user_apply_bonus'),
        ]
        return custom_urls + urls

    def add_purchase(self, request, user_id):
        from bot.models import Purchase, Bot_user
        user = Bot_user.objects.get(id=user_id)
        Purchase.objects.create(bot_user=user)
        messages.success(request, f'Покупка добавлена для {user.name}')
        return HttpResponseRedirect(request.META.get('HTTP_REFERER', '/admin/bot/bot_user/'))

    def get_bonus_amount(self):
        from bot.models import PurchaseAmountForBonus
        obj = PurchaseAmountForBonus.objects.first()
        return obj.amount if obj else 7

    def apply_bonus(self, request, user_id):
        from bot.models import Purchase, Bot_user
        user = Bot_user.objects.get(id=user_id)
        bonus_amount = self.get_bonus_amount()
        purchases = list(user.purchases.filter(is_bonus_applied=False)[:bonus_amount])
        updated = 0
        for purchase in purchases:
            purchase.is_bonus_applied = True
            purchase.save()
            updated += 1
        if updated:
            messages.success(request, f'Бонус применён для {updated} покупок пользователя {user.name}')
        else:
            messages.warning(request, 'Нет покупок для применения бонуса')
        return HttpResponseRedirect(request.META.get('HTTP_REFERER', '/admin/bot/bot_user/'))

    @admin.display(ordering="purchase_count", description="Purchases")
    def purchase_count_with_plus(self, obj):
        count = obj.purchase_count
        plus_url = reverse('admin:bot_user_add_purchase', args=[obj.id])
        plus_btn = f'<a class="btn btn-success" href="{plus_url}"><i class="fas fa-plus"></i></a>'
        return format_html(f'{count} {plus_btn}')
    purchase_count_with_plus.short_description = 'Покупки'

    def bonus_status_with_button(self, obj):
        purchases = obj.purchases.filter(is_bonus_applied=False)
        bonus_amount = self.get_bonus_amount()
        available = purchases.count() // bonus_amount
        if available > 0:
            bonus_text = f'<span style="color:green;">Доступно: {available}</span>'
            bonus_url = reverse('admin:bot_user_apply_bonus', args=[obj.id])
            bonus_btn = f'<a class="btn btn-warning" href="{bonus_url}"><i class="fas fa-gift"></i> Применить</a>'
        else:
            bonus_text = '<span style="color:gray;">Нет</span>'
            bonus_btn = ''
        return format_html(f'{bonus_text} {bonus_btn}')
    bonus_status_with_button.short_description = 'Бонус'

    def edit_button(self, obj):
        change_url = reverse('admin:bot_bot_user_change', args=[obj.id])
        return format_html('<a class="btn btn-primary" href="{}"><i class="fas fa-edit"></i></a>', change_url)
    edit_button.short_description = 'Действие'


class MesageAdmin(admin.ModelAdmin):
    list_display = ['bot_users_name', 'small_text', 'open_photo', 'open_video', 'open_file', 'date']
    list_display_links = None
    fieldsets = (
        ('', {
            'fields': ['bot_users', 'text', 'photo', 'video', 'file'],
            'description': 'Выберите пользователей, которым вы хотите отправить сообщение, или просто оставьте поле пустым, чтобы отправить всем пользователям.', 
        }),

    )
    
    def bot_users_name(self, obj):
        result = ''
        if users:=obj.bot_users.all():
            for user in users:
                result += f'{user.name} {user.phone} | '
        else:
            result = 'Все'
        return result
    bot_users_name.short_description = 'Пользователи бота'

    def small_text(self, obj):
        cut_text = obj.text[:20] + ' ...' if len(obj.text) >= 20 else obj.text
        return format_html(f'<p title={obj.text}>{cut_text}</p>')
    small_text.short_description = 'Текст'

    def open_photo(self, obj):
        if obj.photo:
            change_url = f'/files/{obj.photo}'
            return format_html('<a target="_blank" class="btn btn-success" href="{}"><i class="fas fa-eye"></i> Открыть</a>', change_url)
        return None
    open_photo.short_description = 'Фото'

    def open_video(self, obj):
        if obj.video:
            change_url = f'/files/{obj.video}'
            return format_html('<a target="_blank" class="btn btn-warning" href="{}"><i class="fas fa-eye"></i> Открыть</a>', change_url)
        return None
    open_video.short_description = 'Видео'

    def open_file(self, obj):
        if obj.file:
            change_url = f'/files/{obj.file}'
            return format_html('<a target="_blank" class="btn btn-primary" href="{}"><i class="fas fa-eye"></i> Открыть</a>', change_url)
        return None
    open_file.short_description = 'Файл'

    def get_form(self, request, obj=None, **kwargs):
        form = super(MesageAdmin, self).get_form(request, obj, **kwargs)
        form.base_fields['bot_users'].widget.attrs['style'] = 'width: 20em;'
        return form
    

admin.site.register(Bot_user, Bot_userAdmin)
admin.site.register(Message, MesageAdmin)
admin.site.register(PurchaseAmountForBonus, SingletonModelAdmin)