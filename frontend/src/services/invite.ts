import api from './api';

export interface Invite {
    id: number;
    code: string;
    invite_url: string;
    max_uses: number;
    uses_count: number;
    is_active: boolean;
    created_at: string;
    expires_at: string | null;
}

export interface Invite {
    code: string;
    invite_url: string;
    created_at: string;
}

export const inviteService = {
    async getInvites(eventId: number): Promise<Invite[]> {
        const response = await api.get(`/events/${eventId}/invites/`);
        return response.data;
    },

    async joinByCode(code: string): Promise<{ event_id: number; event_title: string; share_amount: number; status?: string }> {
        const response = await api.post(`/events/join/${code}/`);
        return response.data;
    }
};