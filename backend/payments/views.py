from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Payment
from .serializers import PaymentSerializer
from events.models import Event, Participant

class PaymentViewSet(viewsets.ModelViewSet):
    serializer_class = PaymentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Payment.objects.filter(
            event__participants=self.request.user
        ).order_by('-created_at')

    def perform_create(self, serializer):
        serializer.save()

    @action(detail=False, methods=['get'])
    def my_debt(self, request):
        event_id = request.query_params.get('event_id')

        if not event_id:
            return Response({'error': 'event_id required'}, status=400)

        try:
            event = Event.objects.get(id=event_id)
            participant = Participant.objects.get(user=request.user, event=event)

            return Response({
                'event_id': event.id,
                'event_title': event.title,
                'share_amount': float(participant.share_amount) if participant.share_amount else 0,
                'paid_amount': float(participant.paid_amount),
                'remaining_debt': float(participant.debt),
                'is_paid_full': participant.debt <= 0
            })
        except Event.DoesNotExist:
            return Response({'error': 'Event not found'}, status=404)
        except Participant.DoesNotExist:
            return Response({'error': 'You are not a participant'}, status=403)