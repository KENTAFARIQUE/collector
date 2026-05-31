import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { eventService } from '../services/event';

const CreateEventPage: React.FC = () => {
    const navigate = useNavigate();
    const [formData, setFormData] = useState({
        title: '',
        description: '',
        total_amount: '',
        due_date: '',
    });
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');

    const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) => {
        setFormData({
            ...formData,
            [e.target.name]: e.target.value,
        });
    };

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setLoading(true);
        setError('');

        try {
            const newEvent = await eventService.createEvent({
                title: formData.title,
                description: formData.description,
                total_amount: parseFloat(formData.total_amount),
                due_date: new Date(formData.due_date).toISOString(),
                participant_ids: [], // Пустой массив, участников добавляем через инвайты
            });
            console.log('Created event:', newEvent); // Добавь эту строку
            console.log('Event ID:', newEvent.id);
            // После создания события переходим на страницу события, где можно создать инвайт-ссылки
            navigate(`/events/${newEvent.id}`);
        } catch (err: any) {
            setError(err.response?.data?.message || 'Ошибка создания события');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div>
            <h1 className="mb-20">Создание события</h1>
            <div className="card" style={{ maxWidth: '600px' }}>
                <form onSubmit={handleSubmit}>
                    {error && <div className="error-message">{error}</div>}
                    
                    <label>Название события *</label>
                    <input
                        type="text"
                        name="title"
                        value={formData.title}
                        onChange={handleChange}
                        required
                    />

                    <label>Описание</label>
                    <textarea
                        name="description"
                        value={formData.description}
                        onChange={handleChange}
                        rows={3}
                    />

                    <label>Сумма сбора (₽) *</label>
                    <input
                        type="number"
                        name="total_amount"
                        value={formData.total_amount}
                        onChange={handleChange}
                        required
                        min="0.01"
                        step="0.01"
                    />

                    <label>Дедлайн *</label>
                    <input
                        type="datetime-local"
                        name="due_date"
                        value={formData.due_date}
                        onChange={handleChange}
                        required
                    />

                    <button type="submit" disabled={loading} style={{ width: '100%' }}>
                        {loading ? 'Создание...' : 'Создать событие'}
                    </button>
                </form>
            </div>
        </div>
    );
};

export default CreateEventPage;