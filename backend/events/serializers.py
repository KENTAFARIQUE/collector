from rest_framework import serializers
from .models import Event, Participant, Invite
from users.serializers import UserSerializer


class ParticipantSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    debt = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = Participant
        fields = ['id', 'user', 'full_name', 'share_amount', 'paid_amount', 'debt', 'joined_at']

    def get_full_name(self, obj):
        if obj.user.first_name and obj.user.last_name:
            return f"{obj.user.first_name} {obj.user.last_name}"
        elif obj.user.first_name:
            return obj.user.first_name
        elif obj.user.last_name:
            return obj.user.last_name
        else:
            return obj.user.username


class EventSerializer(serializers.ModelSerializer):
    created_by = UserSerializer(read_only=True)
    participants_data = ParticipantSerializer(source='participant_set', many=True, read_only=True)
    total_collected = serializers.SerializerMethodField()
    progress = serializers.SerializerMethodField()

    class Meta:
        model = Event
        fields = ['id', 'title', 'description', 'total_amount', 'created_by',
                  'created_at', 'due_date', 'status', 'participants_data',
                  'total_collected', 'progress']
        read_only_fields = ['id', 'created_at', 'created_by']

    def get_total_collected(self, obj):
        total = sum(p.paid_amount for p in obj.participant_set.all())
        return float(total)

    def get_progress(self, obj):
        if obj.total_amount > 0:
            total_collected = self.get_total_collected(obj)
            return round((total_collected / float(obj.total_amount)) * 100, 2)
        return 0


class CreateEventSerializer(serializers.ModelSerializer):
    participant_ids = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True,
        required=False,
        default=[]
    )

    class Meta:
        model = Event
        fields = ['id', 'title', 'description', 'total_amount', 'due_date', 'participant_ids']
        read_only_fields = ['id']

    def create(self, validated_data):
        participant_ids = validated_data.pop('participant_ids', [])
        user = self.context['request'].user
        event = Event.objects.create(created_by=user, **validated_data)

        # Добавляем создателя
        Participant.objects.create(user=user, event=event)

        if participant_ids:
            from users.models import User
            share_amount = event.total_amount / (len(participant_ids) + 1)
            for user_id in participant_ids:
                try:
                    participant_user = User.objects.get(id=user_id)
                    Participant.objects.create(
                        user=participant_user,
                        event=event,
                        share_amount=share_amount
                    )
                except User.DoesNotExist:
                    pass
            # Обновляем долю создателя
            participant = Participant.objects.get(user=user, event=event)
            participant.share_amount = share_amount
            participant.save()
        else:
            # Если нет других участников, создатель должен всю сумму
            participant = Participant.objects.get(user=user, event=event)
            participant.share_amount = event.total_amount
            participant.save()

        return event


class InviteSerializer(serializers.ModelSerializer):
    invite_url = serializers.SerializerMethodField()

    class Meta:
        model = Invite
        fields = ['code', 'invite_url', 'created_at']

    def get_invite_url(self, obj):
        return f"http://localhost:3000/join/{obj.code}"
