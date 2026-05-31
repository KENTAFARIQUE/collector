export interface User {
    id: number;
    username: string;
    email: string;
    first_name: string;
    last_name: string;
    full_name: string;
    phone: string;
    balance: string;
}

export interface Event {
    id: number;
    title: string;
    description: string;
    total_amount: number;
    created_by: User;
    created_at: string;
    due_date: string;
    status: 'active' | 'completed' | 'cancelled';
    total_collected: number;
    progress: number;
}

export interface Participant {
    id: number;
    user: User;
    full_name: string;
    share_amount: number;
    paid_amount: number;
    debt: number;
    joined_at?: string;
}

export interface Payment {
    id: number;
    event: Event;
    amount: number;
    payment_type: 'cash' | 'card' | 'transfer';
    comment: string;
    created_at: string;
}

export interface LoginCredentials {
    username: string;
    password: string;
}

export interface RegisterData {
    username: string;
    email: string;
    password: string;
    password2: string;
    first_name?: string;
    last_name?: string;
    phone?: string;
}