import api from './api';
import { User, LoginCredentials, RegisterData } from '../types';

interface Tokens {
    access: string;
    refresh: string;
}

export const authService = {
    async login(credentials: LoginCredentials): Promise<{ user: User; tokens: Tokens }> {
        const response = await api.post('/users/login/', credentials);
        const { access, refresh } = response.data;
        
        // Сохраняем токены
        localStorage.setItem('access_token', access);
        localStorage.setItem('refresh_token', refresh);
        
        // Получаем профиль пользователя
        const userResponse = await api.get('/users/profile/', {
            headers: { Authorization: `Bearer ${access}` }
        });
        
        return { user: userResponse.data, tokens: { access, refresh } };
    },

    async register(data: RegisterData): Promise<{ user: User }> {
        const response = await api.post('/users/register/', data);
        return { user: response.data };
    },

    async logout(): Promise<void> {
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
    },

    async getProfile(): Promise<User> {
        const token = localStorage.getItem('access_token');
        const response = await api.get('/users/profile/', {
            headers: { Authorization: `Bearer ${token}` }
        });
        return response.data;
    },

    async updateProfile(data: Partial<User>): Promise<User> {
        const token = localStorage.getItem('access_token');
        const response = await api.patch('/users/profile/', data, {
            headers: { Authorization: `Bearer ${token}` }
        });
        return response.data;
    },

    async refreshToken(): Promise<string | null> {
        const refresh = localStorage.getItem('refresh_token');
        if (!refresh) return null;
        
        try {
            const response = await api.post('/users/refresh/', { refresh });
            const { access } = response.data;
            localStorage.setItem('access_token', access);
            return access;
        } catch (error) {
            this.logout();
            return null;
        }
    },

    getAccessToken(): string | null {
        return localStorage.getItem('access_token');
    },

    isAuthenticated(): boolean {
        return !!localStorage.getItem('access_token');
    }
};