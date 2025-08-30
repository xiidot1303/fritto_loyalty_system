from bot.bot import *
import re
from bot.services.barcode_service import generate_barcode
import datetime


async def _to_the_select_lang(update: Update):
    await update_message_reply_text(
        update,
        "Bot tilini tanlang\n\nВыберите язык бота",
        reply_markup=await reply_keyboard_markup([Strings.uz_ru]),

    )
    return SELECT_LANG


async def _to_the_get_name(update: Update):
    await update_message_reply_text(
        update=update,
        text=Strings(user_id=update.effective_user.id).type_name,
        reply_markup=await reply_keyboard_markup([[Strings(user_id=update.effective_user.id).back]], one_time_keyboard=True),
    )
    return GET_NAME


async def _to_the_get_birthday(update: Update):
    await update_message_reply_text(
        update=update,
        text=Strings(user_id=update.effective_user.id).type_birthday,
        reply_markup=await reply_keyboard_markup([[Strings(user_id=update.effective_user.id).back]], one_time_keyboard=True),
    )
    return GET_BIRTHDAY


async def _to_the_get_contact(update: Update):
    i_contact = KeyboardButton(
        text=Strings(
            user_id=update.effective_user.id).leave_number, request_contact=True
    )
    await update_message_reply_text(
        update,
        Strings(user_id=update.effective_user.id).send_number,
        reply_markup=await reply_keyboard_markup(
            [[i_contact], [
                Strings(user_id=update.effective_user.id).back]], one_time_keyboard=True
        ),
    )
    return GET_CONTACT


async def select_lang(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    if "UZ" in text:
        lang = 0
    elif "RU" in text:
        lang = 1
    else:
        return await _to_the_select_lang(update)

    await get_or_create(user_id=update.effective_chat.id)
    obj = await get_object_by_user_id(user_id=update.effective_chat.id)
    obj.lang = lang
    obj.username = update.effective_chat.username
    obj.firstname = update.effective_chat.first_name
    obj.name = update.message.chat.first_name
    obj.phone = ''
    await obj.asave()

    return await _to_the_get_name(update)


async def get_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.text == Strings(user_id=update.effective_user.id).back:
        return await _to_the_select_lang(update)

    obj = await get_object_by_user_id(user_id=update.effective_chat.id)
    obj.name = update.message.text
    obj.username = update.effective_chat.username
    obj.firstname = update.effective_chat.first_name
    await obj.asave()
    return await _to_the_get_birthday(update)


async def get_birthday(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.text == Strings(user_id=update.effective_user.id).back:
        return await _to_the_get_name(update)

    birthday = update.message.text
    if not re.match(r"^\d{2}\.\d{2}\.\d{4}$", birthday):
        await update_message_reply_text(
            update,
            Strings(user_id=update.effective_user.id).type_birthday,
            reply_markup=await reply_keyboard_markup([[Strings(user_id=update.effective_user.id).back]], one_time_keyboard=True),
        )
        return GET_BIRTHDAY
    obj = await get_object_by_user_id(user_id=update.effective_chat.id)
    try:
        obj.birthday_date = datetime.datetime.strptime(birthday, "%d.%m.%Y").date()
        await obj.asave()
    except:
        await update_message_reply_text(
            update,
            Strings(user_id=update.effective_user.id).type_birthday,
            reply_markup=await reply_keyboard_markup([[Strings(user_id=update.effective_user.id).back]], one_time_keyboard=True),
        )
        return GET_BIRTHDAY

    return await _to_the_get_contact(update)


async def get_contact(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.text == Strings(user_id=update.effective_user.id).back:
        return await _to_the_get_birthday(update)

    if update.message.contact is None or not update.message.contact:
        phone_number = update.message.text
    else:
        phone_number = update.message.contact.phone_number
    # check that phone is available or no
    is_available = await Bot_user.objects.filter(phone=phone_number).afirst()
    if is_available:
        await update_message_reply_text(update, Strings(user_id=update.effective_user.id).number_is_logged)
        return GET_CONTACT
    obj = await get_object_by_user_id(user_id=update.message.chat.id)
    obj.phone = phone_number
    await obj.asave()

    context.job_queue.run_once(
        set_barcode_job, when=0, data=obj.id, user_id=obj.user_id)
    await main_menu(update, context)
    return ConversationHandler.END

async def set_barcode_job(context: CustomContext):
    user_id = context.job.data
    obj = await Bot_user.objects.filter(id=user_id).afirst()
    if not obj:
        return

    # Ensure barcode is 12 digits and starts with '3037'
    user_id_str = str(obj.user_id)
    barcode = '3037' + user_id_str.zfill(8)
    file_name, content_file = await generate_barcode(user_id=obj.user_id, barcode=barcode)
    obj.barcode = barcode
    await sync_to_async(obj.barcode_image.save)(file_name, content_file, save=True)
    await obj.asave()

    return None


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    return await _to_the_select_lang(update)