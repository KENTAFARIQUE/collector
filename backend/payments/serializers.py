from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Payment
from users.serializers import UserSerializer
from events.serializers import EventSerializer
from events.models import Event, Participant

User = get_user_model()


class PaymentSerializer(serializers.ModelSerializer):
    from_user = UserSerializer(read_only=True)
    to_user = UserSerializer(read_only=True)
    event = EventSerializer(read_only=True)
    event_id = serializers.IntegerField(write_only=True)
    to_user_id = serializers.IntegerField(write_only=True, required=False, allow_null=True)

    class Meta:
        model = Payment
        fields = ['id', 'event', 'event_id', 'from_user', 'to_user', 'to_user_id',
                  'amount', 'payment_type', 'comment', 'created_at']
        read_only_fields = ['id', 'created_at', 'from_user']

    def validate(self, data):
        request = self.context.get('request')
        event_id = data.get('event_id')
        amount = data.get('amount')
        to_user_id = data.get('to_user_id')

        if amount <= 0:
            raise serializers.ValidationError({"amount": "Amount must be greater than zero"})

        try:
            event = Event.objects.get(id=event_id)
        except Event.DoesNotExist:
            raise serializers.ValidationError({"event_id": "Event not found"})

        if event.status != 'active':
            raise serializers.ValidationError({"event_id": "Cannot pay for completed or cancelled event"})

        from_user = request.user

        try:
            participant = Participant.objects.get(user=from_user, event=event)
        except Participant.DoesNotExist:
            raise serializers.ValidationError({"from_user": "You are not a participant of this event"})

        if to_user_id:
            try:
                to_user = User.objects.get(id=to_user_id)
                Participant.objects.get(user=to_user, event=event)
                data['to_user'] = to_user
            except User.DoesNotExist:
                raise serializers.ValidationError({"to_user_id": "User not found"})
            except Participant.DoesNotExist:
                raise serializers.ValidationError({"to_user_id": "Recipient is not a participant of this event"})
        else:
            data['to_user'] = event.created_by

        remaining_debt = participant.debt
        if remaining_debt > 0 and amount > remaining_debt:
            raise serializers.ValidationError({
                "amount": f"Amount exceeds your remaining debt. You owe {remaining_debt}"
            })

        data['event'] = event
        data['from_user'] = from_user

        return data

    def create(self, validated_data):
        event = validated_data['event']
        from_user = validated_data['from_user']
        to_user = validated_data.get('to_user')
        amount = validated_data['amount']
        payment_type = validated_data.get('payment_type', 'cash')
        comment = validated_data.get('comment', '')

        payment = Payment.objects.create(
            event=event,
            from_user=from_user,
            to_user=to_user,
            amount=amount,
            payment_type=payment_type,
            comment=comment
        )

        participant = Participant.objects.get(user=from_user, event=event)
        participant.paid_amount += amount
        participant.save()

        return payment