from rest_framework import viewsets, permissions, status, generics
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Sum
from django.utils import timezone
from .models import Event, Participant, Invite
from .serializers import EventSerializer, CreateEventSerializer, ParticipantSerializer, InviteSerializer
from .permissions import IsEventCreator, IsEventParticipant


class EventViewSet(viewsets.ModelViewSet):
    serializer_class = EventSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # Правильный способ получить события, где пользователь является участником
        return Event.objects.filter(participant__user=self.request.user).distinct()

    def get_serializer_class(self):
        if self.action == 'create':
            return CreateEventSerializer
        return EventSerializer

    def get_permissions(self):
        if self.action in ['update', 'partial_update', 'destroy', 'add_participant',
                           'remove_participant', 'update_total_amount']:
            return [permissions.IsAuthenticated(), IsEventCreator()]
        return [permissions.IsAuthenticated()]

    def perform_create(self, serializer):
        event = serializer.save()
        # Автоматически создаём инвайт-ссылку для события
        Invite.objects.get_or_create(event=event, created_by=self.request.user)

    @action(detail=True, methods=['post'])
    def add_participant(self, request, pk=None):
        event = self.get_object()
        user_id = request.data.get('user_id')

        from users.models import User
        try:
            user = User.objects.get(id=user_id)

            if user == event.created_by:
                return Response({'error': 'Creator is already a participant'},
                                status=status.HTTP_400_BAD_REQUEST)

            participant, created = Participant.objects.get_or_create(
                user=user,
                event=event
            )

            if created:
                participants_count = event.participant_set.count()
                new_share = event.total_amount / participants_count
                for p in event.participant_set.all():
                    p.share_amount = new_share
                    p.save()
                return Response({'status': 'participant added', 'share_amount': float(new_share)})
            return Response({'error': 'already participant'}, status=status.HTTP_400_BAD_REQUEST)
        except User.DoesNotExist:
            return Response({'error': 'user not found'}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=True, methods=['delete'])
    def remove_participant(self, request, pk=None):
        event = self.get_object()
        user_id = request.data.get('user_id')

        from users.models import User
        try:
            user = User.objects.get(id=user_id)

            if user == event.created_by:
                return Response({'error': 'Cannot remove event creator'},
                                status=status.HTTP_400_BAD_REQUEST)

            participant = Participant.objects.filter(user=user, event=event)
            if participant.exists():
                participant.delete()

                if event.participant_set.count() > 0:
                    participants_count = event.participant_set.count()
                    new_share = event.total_amount / participants_count
                    for p in event.participant_set.all():
                        p.share_amount = new_share
                        p.save()

                return Response({'status': 'participant removed'})
            return Response({'error': 'participant not found'}, status=status.HTTP_404_NOT_FOUND)
        except User.DoesNotExist:
            return Response({'error': 'user not found'}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=True, methods=['post'])
    def update_total_amount(self, request, pk=None):
        event = self.get_object()
        new_total_amount = request.data.get('total_amount')

        if not new_total_amount:
            return Response({'error': 'total_amount is required'},
                            status=status.HTTP_400_BAD_REQUEST)

        try:
            new_total_amount = float(new_total_amount)
            old_total_amount = float(event.total_amount)

            event.total_amount = new_total_amount
            event.save()

            participants_count = event.participant_set.count()
            if participants_count > 0:
                new_share = new_total_amount / participants_count
                for p in event.participant_set.all():
                    p.share_amount = new_share
                    p.save()

            return Response({
                'status': 'total_amount updated',
                'old_amount': old_total_amount,
                'new_amount': new_total_amount,
                'new_share_per_person': float(new_share) if participants_count > 0 else 0
            })
        except ValueError:
            return Response({'error': 'invalid amount'}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['get'])
    def participants_list(self, request, pk=None):
        event = self.get_object()
        participants = event.participant_set.all()
        serializer = ParticipantSerializer(participants, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def debts(self, request, pk=None):
        event = self.get_object()
        participants = event.participant_set.all()

        debts = []
        for p in participants:
            debt = p.debt
            if debt > 0:
                debts.append({
                    'user_id': p.user.id,
                    'username': p.user.username,
                    'debt': float(debt),
                    'paid_amount': float(p.paid_amount),
                    'share_amount': float(p.share_amount) if p.share_amount else 0
                })

        total_paid = participants.aggregate(total=Sum('paid_amount'))['total'] or 0

        return Response({
            'debts': debts,
            'total_collected': float(total_paid),
            'total_needed': float(event.total_amount),
            'remaining': float(event.total_amount) - float(total_paid)
        })

    @action(detail=True, methods=['post'])
    def create_invite(self, request, pk=None):
        event = self.get_object()

        if event.created_by != request.user:
            return Response({'error': 'Only event creator can create invites'},
                            status=status.HTTP_403_FORBIDDEN)

        invite, created = Invite.objects.get_or_create(
            event=event,
            defaults={'created_by': request.user}
        )

        serializer = InviteSerializer(invite, context={'request': request})
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def invites(self, request, pk=None):
        event = self.get_object()

        # Разрешаем просмотр инвайтов только создателю
        if event.created_by != request.user:
            return Response({'error': 'Only event creator can view invites'},
                            status=status.HTTP_403_FORBIDDEN)

        # Используем invite (единственное число), так как OneToOneField
        invite = getattr(event, 'invite', None)
        if not invite:
            return Response([], status=status.HTTP_200_OK)

        serializer = InviteSerializer(invite, context={'request': request})
        return Response([serializer.data])

    @action(detail=True, methods=['delete'])
    def revoke_invite(self, request, pk=None):
        event = self.get_object()
        invite_id = request.data.get('invite_id')

        if event.created_by != request.user:
            return Response({'error': 'Only event creator can revoke invites'},
                            status=status.HTTP_403_FORBIDDEN)

        try:
            invite = event.invites.get(id=invite_id)
            invite.is_active = False
            invite.save()
            return Response({'status': 'invite revoked'})
        except Invite.DoesNotExist:
            return Response({'error': 'Invite not found'}, status=status.HTTP_404_NOT_FOUND)


class JoinByInviteView(generics.GenericAPIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, code):
        try:
            invite = Invite.objects.select_related('event').get(code=code, event__status='active')
        except Invite.DoesNotExist:
            return Response({'error': 'Invalid or expired invite link'}, status=status.HTTP_404_NOT_FOUND)

        event = invite.event

        # Проверяем, не участник ли уже
        if Participant.objects.filter(user=request.user, event=event).exists():
            return Response({
                'status': 'already_participant',
                'event_id': event.id,
                'event_title': event.title,
                'message': 'You are already a participant'
            }, status=status.HTTP_200_OK)

        participants_count = event.participant_set.count()
        new_share = event.total_amount / (participants_count + 1)

        Participant.objects.create(
            user=request.user,
            event=event,
            share_amount=new_share
        )

        # Пересчитываем доли для всех участников
        for p in event.participant_set.exclude(user=request.user):
            p.share_amount = new_share
            p.save()

        return Response({
            'status': 'joined',
            'event_id': event.id,
            'event_title': event.title,
            'share_amount': float(new_share)
        }, status=status.HTTP_200_OK)