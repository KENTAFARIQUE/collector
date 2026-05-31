import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    MessageHandler, filters, ContextTypes
)
from telegram.error import BadRequest
from django.conf import settings
from .services import (
    get_user_by_telegram_id, create_telegram_link, delete_telegram_link,
    get_active_events, get_event_status, add_payment, get_upcoming_deadlines,
    get_my_debts, authenticate_user, get_participant_info
)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    db_user = await get_user_by_telegram_id(user_id)

    if db_user:
        await update.message.reply_text(
            f"С возвращением, {db_user.username}!\n\n"
            "Ваш аккаунт уже привязан. Используйте /help для списка команд."
        )
    else:
        # Сбрасываем состояние аутентификации если было
        if context.user_data.get('awaiting_auth'):
            context.user_data.pop('awaiting_auth')

        keyboard = [
            [InlineKeyboardButton("Привязать аккаунт", callback_data='link_account')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await update.message.reply_text(
            "Добро пожаловать в Collector - систему учета групповых финансов!\n\n"
            "Я помогу отслеживать сборы денег в вашей группе.\n\n"
            "Для начала работы привяжите ваш аккаунт.",
            reply_markup=reply_markup
        )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    db_user = await get_user_by_telegram_id(user_id)

    if not db_user:
        await update.message.reply_text(
            "Ваш аккаунт не привязан. Используйте /start и нажмите 'Привязать аккаунт'"
        )
        return

    help_text = (
        "Доступные команды:\n\n"
        "/status - текущий статус всех активных сборов\n"
        "/events - список моих событий\n"
        "/debts - мой общий долг по всем сборам\n"
        "/pay [сумма] [название] - отметить платеж\n"
        "   Пример: /pay 500 День рождения\n"
        "/deadlines - ближайшие дедлайны (3 дня)\n"
        "/event [название] - детальная информация о событии\n"
        "/unlink - отвязать аккаунт\n"
        "/help - эта справка"
    )
    await update.message.reply_text(help_text)


async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user = await get_user_by_telegram_id(user_id)

    if not user:
        await update.message.reply_text("Сначала привяжите аккаунт через /start")
        return

    events = await get_active_events(user)

    if not events:
        await update.message.reply_text("У вас нет активных сборов")
        return

    for event in events:
        status = await get_event_status(event)

        report = f"*{status['title']}*\n"
        report += f"Собрано: {status['total_collected']:.2f} / {status['total_amount']:.2f} руб.\n"

        bar_length = 10
        filled = int(status['progress'] / 10)
        bar = '█' * filled + '░' * (bar_length - filled)
        report += f"Прогресс: {bar} {status['progress']:.1f}%\n"

        if status['days_left'] is not None:
            if status['days_left'] < 0:
                report += "Дедлайн просрочен!\n"
            elif status['days_left'] == 0:
                report += "Дедлайн сегодня!\n"
            else:
                report += f"Осталось дней: {status['days_left']}\n"

        if status['not_paid']:
            report += f"\nНе заплатили ({len(status['not_paid'])}):\n"
            for np in status['not_paid'][:10]:
                report += f"• {np['username']}: должен {np['debt']:.2f} руб.\n"
        else:
            report += "\nВсе заплатили!\n"

        await update.message.reply_text(report, parse_mode='Markdown')


async def events_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user = await get_user_by_telegram_id(user_id)

    if not user:
        await update.message.reply_text("Сначала привяжите аккаунт через /start")
        return

    events = await get_active_events(user)

    if not events:
        await update.message.reply_text("У вас нет активных сборов")
        return

    keyboard = []
    for event in events:
        keyboard.append([InlineKeyboardButton(
            event.title, callback_data=f"event_{event.id}"
        )])

    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        "Ваши активные события. Выберите для деталей:",
        reply_markup=reply_markup
    )


async def debts_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user = await get_user_by_telegram_id(user_id)

    if not user:
        await update.message.reply_text("Сначала привяжите аккаунт через /start")
        return

    total_debt, events_data = await get_my_debts(user)

    if total_debt == 0:
        await update.message.reply_text("У вас нет долгов по всем сборам!")
        return

    report = f"Общий долг: {total_debt:.2f} руб.\n\n"
    report += "По событиям:\n"

    for ed in events_data:
        report += f"• {ed['event_title']}: {ed['debt']:.2f} руб. (до {ed['due_date']})\n"

    report += "\nИспользуйте /pay [сумма] [событие] чтобы оплатить"

    await update.message.reply_text(report)


async def pay_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user = await get_user_by_telegram_id(user_id)

    if not user:
        await update.message.reply_text("Сначала привяжите аккаунт через /start")
        return

    args = context.args
    if len(args) < 2:
        await update.message.reply_text(
            "Формат: /pay [сумма] [название события]\n"
            "Пример: /pay 500 День рождения"
        )
        return

    try:
        amount = float(args[0])
    except ValueError:
        await update.message.reply_text("Сумма должна быть числом")
        return

    event_title = ' '.join(args[1:])
    events = await get_active_events(user)

    matching = [e for e in events if event_title.lower() in e.title.lower()]

    if not matching:
        await update.message.reply_text(f"Событие '{event_title}' не найдено")
        return

    if len(matching) > 1:
        keyboard = []
        for e in matching[:5]:
            keyboard.append([InlineKeyboardButton(
                e.title, callback_data=f"pay_{e.id}_{amount}"
            )])
        reply_markup = InlineKeyboardMarkup(keyboard)

        await update.message.reply_text(
            f"Платеж на {amount:.2f} руб. Выберите событие:",
            reply_markup=reply_markup
        )
        return

    event = matching[0]
    success, result = await add_payment(user, event.id, amount)

    if success:
        await update.message.reply_text(
            f"Платеж зачислен!\n"
            f"{amount:.2f} руб. -> {event.title}"
        )
    else:
        await update.message.reply_text(f"Ошибка: {result}")


async def deadlines_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user = await get_user_by_telegram_id(user_id)

    if not user:
        await update.message.reply_text("Сначала привяжите аккаунт через /start")
        return

    deadlines = await get_upcoming_deadlines(user, days=7)

    if not deadlines:
        await update.message.reply_text("В ближайшие 7 дней нет дедлайнов")
        return

    report = "Ближайшие дедлайны:\n\n"

    for event in deadlines:
        from datetime import datetime
        days_left = (event.due_date - datetime.now()).days
        emoji = "🔴" if days_left <= 1 else "🟡" if days_left <= 3 else "🟢"

        report += f"{emoji} {event.title}\n"
        report += f"   {event.due_date.strftime('%d.%m.%Y')} (через {days_left} дн.)\n\n"

    await update.message.reply_text(report)


async def event_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user = await get_user_by_telegram_id(user_id)

    if not user:
        await update.message.reply_text("Сначала привяжите аккаунт через /start")
        return

    args = context.args
    if not args:
        await update.message.reply_text("Укажите название события: /event [название]")
        return

    event_title = ' '.join(args)
    events = await get_active_events(user)

    matching = [e for e in events if event_title.lower() in e.title.lower()]

    if not matching:
        await update.message.reply_text(f"Событие '{event_title}' не найдено")
        return

    event = matching[0]
    status = await get_event_status(event)

    participant_info = await get_participant_info(user, event.id)

    report = f"*{status['title']}*\n\n"
    report += f"Описание: {status['description'] or 'Нет'}\n"
    report += f"Статус: {'Активен' if status['status'] == 'active' else 'Завершен'}\n"
    report += f"Сумма сбора: {status['total_amount']:.2f} руб.\n"
    report += f"Собрано: {status['total_collected']:.2f} руб.\n"
    report += f"Участников: {status['total_participants']}\n"
    report += f"Дедлайн: {status['due_date']}\n\n"

    if participant_info:
        report += f"*Ваш взнос:*\n"
        report += f"Доля: {participant_info['share_amount']:.2f} руб.\n"
        report += f"Заплатили: {participant_info['paid_amount']:.2f} руб.\n"

        if participant_info['debt'] > 0:
            report += f"Осталось: {participant_info['debt']:.2f} руб.\n"
        else:
            report += f"Вы полностью рассчитались!\n"

    await update.message.reply_text(report, parse_mode='Markdown')


async def unlink_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    db_user = await get_user_by_telegram_id(user_id)

    if not db_user:
        await update.message.reply_text("Аккаунт не привязан")
        return

    await delete_telegram_link(user_id)
    await update.message.reply_text("Аккаунт отвязан. Чтобы привязать снова, используйте /start")


async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query

    try:
        await query.answer()
    except BadRequest as e:
        if "Query is too old" in str(e):
            await query.message.edit_text("Эта кнопка устарела. Пожалуйста, выполните команду заново.")
        return

    data = query.data

    if data == 'link_account':
        context.user_data['awaiting_auth'] = True
        try:
            await query.edit_message_text(
                "Введите ваш логин и пароль в формате:\n"
                "логин:пароль\n\n"
                "Пример: ivan:password123"
            )
        except BadRequest:
            await query.message.reply_text(
                "Введите ваш логин и пароль в формате:\n"
                "логин:пароль\n\n"
                "Пример: ivan:password123"
            )

    elif data.startswith('event_'):
        event_id = int(data.split('_')[1])
        user_id = update.effective_user.id
        user = await get_user_by_telegram_id(user_id)

        if user:
            events = await get_active_events(user)
            event = next((e for e in events if e.id == event_id), None)
            if event:
                status = await get_event_status(event)
                report = f"*{status['title']}*\n\n"
                report += f"Собрано: {status['total_collected']:.2f} / {status['total_amount']:.2f} руб.\n"

                if status['not_paid']:
                    report += f"\nДолжники:\n"
                    for np in status['not_paid'][:5]:
                        report += f"• {np['username']}: {np['debt']:.2f} руб.\n"

                try:
                    await query.edit_message_text(report, parse_mode='Markdown')
                except BadRequest:
                    await query.message.reply_text(report, parse_mode='Markdown')

    elif data.startswith('pay_'):
        parts = data.split('_')
        event_id = int(parts[1])
        amount = float(parts[2])

        user_id = update.effective_user.id
        user = await get_user_by_telegram_id(user_id)

        if user:
            success, result = await add_payment(user, event_id, amount)
            if success:
                try:
                    await query.edit_message_text(f"Платеж на {amount:.2f} руб. зачислен!")
                except BadRequest:
                    await query.message.reply_text(f"Платеж на {amount:.2f} руб. зачислен!")
            else:
                try:
                    await query.edit_message_text(f"Ошибка: {result}")
                except BadRequest:
                    await query.message.reply_text(f"Ошибка: {result}")


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get('awaiting_auth'):
        text = update.message.text

        if ':' in text:
            username, password = text.split(':', 1)
            user = await authenticate_user(username, password)

            if user:
                await create_telegram_link(
                    telegram_id=update.effective_user.id,
                    user_id=user.id,
                    chat_id=update.effective_chat.id
                )

                context.user_data.pop('awaiting_auth')
                await update.message.reply_text(
                    f"Аккаунт {user.username} успешно привязан!\n\n"
                    "Теперь доступны все команды. Введите /help для справки."
                )
            else:
                # Не удаляем состояние, даём ещё одну попытку
                await update.message.reply_text(
                    "Неверный логин или пароль. Попробуйте снова\n"
                    "Формат: логин:пароль\n\n"
                    "Или нажмите /start для отмены"
                )
        else:
            await update.message.reply_text(
                "Неверный формат. Используйте: логин:пароль\n\n"
                "Или нажмите /start для отмены"
            )
        return

    await update.message.reply_text(
        "Неизвестная команда. Используйте /help для списка команд"
    )

def run_bot():
    application = Application.builder().token(settings.TELEGRAM_BOT_TOKEN).build()

    application.add_handler(CommandHandler('start', start))
    application.add_handler(CommandHandler('help', help_command))
    application.add_handler(CommandHandler('status', status_command))
    application.add_handler(CommandHandler('events', events_command))
    application.add_handler(CommandHandler('debts', debts_command))
    application.add_handler(CommandHandler('pay', pay_command))
    application.add_handler(CommandHandler('deadlines', deadlines_command))
    application.add_handler(CommandHandler('event', event_command))
    application.add_handler(CommandHandler('unlink', unlink_command))

    application.add_handler(CallbackQueryHandler(button_callback))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("Telegram бот запущен...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)