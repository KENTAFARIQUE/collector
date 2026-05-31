from asgiref.sync import sync_to_async
from django.db.models import Sum
from decimal import Decimal
from datetime import datetime, timedelta
from events.models import Event, Participant
from payments.models import Payment
from django.contrib.auth import get_user_model
from .models import TelegramLink
from django.utils import timezone

User = get_user_model()


@sync_to_async
def get_user_by_telegram_id(telegram_id):
    try:
        link = TelegramLink.objects.select_related('user').get(telegram_id=telegram_id, is_active=True)
        return link.user
    except TelegramLink.DoesNotExist:
        return None


@sync_to_async
def create_telegram_link(telegram_id, user_id, chat_id=None):
    user = User.objects.get(id=user_id)
    link, created = TelegramLink.objects.get_or_create(
        telegram_id=telegram_id,
        defaults={'user': user, 'chat_id': chat_id}
    )
    if not created and link.user != user:
        link.user = user
        link.save()
    return link


@sync_to_async
def delete_telegram_link(telegram_id):
    return TelegramLink.objects.filter(telegram_id=telegram_id).delete()


@sync_to_async
def get_user_events(user):
    return list(Event.objects.filter(participant__user=user).distinct().order_by('-created_at'))


@sync_to_async
def get_active_events(user):
    return list(Event.objects.filter(participant__user=user, status='active').distinct().order_by('due_date'))


@sync_to_async
def get_event_status(event):
    participants = event.participant_set.all()
    total_participants = participants.count()
    total_collected = participants.aggregate(total=Sum('paid_amount'))['total'] or 0
    total_collected = float(total_collected)

    not_paid = []
    for p in participants:
        debt = p.debt
        if debt > 0:
            not_paid.append({
                'username': p.user.username,
                'debt': float(debt)
            })

    progress = (total_collected / float(event.total_amount)) * 100 if event.total_amount > 0 else 0

    # Исправлено: используем timezone.now() вместо datetime.now()
    days_left = (event.due_date - timezone.now()).days if event.due_date else None

    return {
        'id': event.id,
        'title': event.title,
        'description': event.description,
        'total_amount': float(event.total_amount),
        'total_collected': total_collected,
        'total_participants': total_participants,
        'progress': progress,
        'not_paid': not_paid,
        'days_left': days_left,
        'status': event.status,
        'due_date': event.due_date.strftime('%d.%m.%Y %H:%M') if event.due_date else 'Не указан'
    }


@sync_to_async
def add_payment(user, event_id, amount):
    try:
        from decimal import Decimal
        amount_decimal = Decimal(str(amount))

        event = Event.objects.get(id=event_id, participant__user=user)

        if event.status != 'active':
            return False, "Событие уже завершено или отменено"

        participant = Participant.objects.get(user=user, event=event)
        remaining_debt = participant.debt

        if amount_decimal > remaining_debt:
            return False, f"Сумма превышает ваш долг. Вы должны {remaining_debt:.2f} руб."

        payment = Payment.objects.create(
            event=event,
            from_user=user,
            to_user=event.created_by,
            amount=amount_decimal,
            payment_type='cash',
            comment='Через Telegram бота'
        )

        participant.paid_amount += amount_decimal
        participant.save()

        return True, payment
    except Event.DoesNotExist:
        return False, "Событие не найдено"
    except Participant.DoesNotExist:
        return False, "Вы не участник этого события"

@sync_to_async
def get_upcoming_deadlines(user, days=3):
    now = datetime.now()
    deadline_date = now + timedelta(days=days)

    events = Event.objects.filter(
        participant__user=user,
        due_date__gte=now,
        due_date__lte=deadline_date,
        status='active'
    ).distinct().order_by('due_date')

    return list(events)


@sync_to_async
def get_my_debts(user):
    participants = Participant.objects.filter(user=user, event__status='active')

    total_debt = 0
    events_data = []

    for p in participants:
        debt = p.debt
        if debt > 0:
            total_debt += debt
            events_data.append({
                'event_id': p.event.id,
                'event_title': p.event.title,
                'debt': float(debt),
                'due_date': p.event.due_date.strftime('%d.%m.%Y')
            })

    return float(total_debt), events_data


@sync_to_async
def authenticate_user(username, password):
    from django.contrib.auth import authenticate
    return authenticate(username=username, password=password)


@sync_to_async
def get_user_by_username(username):
    try:
        return User.objects.get(username=username)
    except User.DoesNotExist:
        return None


@sync_to_async
def get_participant_info(user, event_id):
    try:
        event = Event.objects.get(id=event_id)
        participant = Participant.objects.get(user=user, event=event)
        return {
            'event_title': event.title,
            'share_amount': float(participant.share_amount) if participant.share_amount else 0,
            'paid_amount': float(participant.paid_amount),
            'debt': float(participant.debt),
            'is_paid': participant.debt <= 0
        }
    except (Event.DoesNotExist, Participant.DoesNotExist):
        return None