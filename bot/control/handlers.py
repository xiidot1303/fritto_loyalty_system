from bot import *
from telegram.ext import (
    CommandHandler,
    MessageHandler,
    filters,
    CallbackQueryHandler,
    InlineQueryHandler,
    TypeHandler,
    ConversationHandler
)

from bot.resources.conversationList import *

from bot.bot import (
    main, login
)

exceptions_for_filter_text = (~filters.COMMAND) & (~filters.Text(Strings.main_menu))


login_handler = ConversationHandler(
    entry_points=[CommandHandler("start", main.start)],
    states={
        SELECT_LANG: [MessageHandler(
            filters.Text(Strings.uz_ru) & exceptions_for_filter_text,
            login.select_lang
        )],
        GET_NAME: [MessageHandler(filters.TEXT & exceptions_for_filter_text, login.get_name)],
        GET_BIRTHDAY: [MessageHandler(filters.TEXT & exceptions_for_filter_text, login.get_birthday)],
        GET_CONTACT: [MessageHandler(filters.ALL & exceptions_for_filter_text, login.get_contact)],
    },
    fallbacks=[
        CommandHandler('start', login.start)
    ],
    name="login",
    persistent=True,

)

my_barcode_handler = MessageHandler(filters.Text(Strings.my_barcode), main.my_barcode)
my_bonuses_handler = MessageHandler(filters.Text(Strings.my_bonuses), main.my_bonuses)

handlers = [
    login_handler,
    my_barcode_handler,
    my_bonuses_handler,
    TypeHandler(type=NewsletterUpdate, callback=main.newsletter_update)
]