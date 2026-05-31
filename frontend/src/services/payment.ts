import api from './api';
import { Payment } from '../types';

export const paymentService = {
    async getPayments(): Promise<Payment[]> {
        const response = await api.get('/payments/');
        return response.data.results || response.data;
    },

    async createPayment(data: {
        event_id: number;
        amount: number;
        payment_type: string;
        comment?: string;
    }): Promise<Payment> {
        const response = await api.post('/payments/', data);
        return response.data;
    },

    async getMyDebt(eventId: number): Promise<{
    remaining_debt: number;
    share_amount: number;
    paid_amount: number;
    is_paid_full: boolean;
}> {
    if (!eventId || isNaN(eventId)) {
        throw new Error('Invalid event ID');
    }
    const response = await api.get('/payments/my_debt/', { params: { event_id: eventId } });
    return response.data;
},
};