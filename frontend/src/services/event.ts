import api from './api';
import { Event, Participant } from '../types';


export const eventService = {
    async getEvents(): Promise<Event[]> {
        const response = await api.get('/events/');
        return response.data.results || response.data;
    },

    async getEvent(id: number): Promise<Event> {
        if (!id || isNaN(id)) {
            throw new Error('Invalid event ID');
        }
        const response = await api.get(`/events/${id}/`);
        return response.data;
    },

    async createEvent(data: {
        title: string;
        description: string;
        total_amount: number;
        due_date: string;
        participant_ids?: number[];
    }): Promise<Event> {
        const response = await api.post('/events/', data);
        return response.data;
    },

    async updateEvent(id: number, data: Partial<Event>): Promise<Event> {
        const response = await api.patch(`/events/${id}/`, data);
        return response.data;
    },

    async deleteEvent(id: number): Promise<void> {
        await api.delete(`/events/${id}/`);
    },

    async addParticipant(eventId: number, userId: number): Promise<void> {
        await api.post(`/events/${eventId}/add_participant/`, { user_id: userId });
    },

    async removeParticipant(eventId: number, userId: number): Promise<void> {
        await api.delete(`/events/${eventId}/remove_participant/`, { data: { user_id: userId } });
    },

    async updateTotalAmount(eventId: number, totalAmount: number): Promise<void> {
        await api.post(`/events/${eventId}/update_total_amount/`, { total_amount: totalAmount });
    },
    

    async getParticipants(eventId: number): Promise<Participant[]> {
    const response = await api.get(`/events/${eventId}/participants_list/`);
    return response.data;
},

    async getDebts(eventId: number): Promise<{ debts: Array<{ user_id: number; username: string; debt: number }> }> {
        const response = await api.get(`/events/${eventId}/debts/`);
        return response.data;
    },
};