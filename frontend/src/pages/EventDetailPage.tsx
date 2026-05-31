import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { eventService } from '../services/event';
import { paymentService } from '../services/payment';
import { Event, Participant } from '../types';
import InviteLink from '../components/InviteLink';
import { useAuth } from '../contexts/AuthContext';

const EventDetailPage: React.FC = () => {
    const { id } = useParams<{ id: string }>();
    const navigate = useNavigate();
    const { user } = useAuth();
    const [event, setEvent] = useState<Event | null>(null);
    const [participants, setParticipants] = useState<Participant[]>([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState('');
    const [paymentAmount, setPaymentAmount] = useState('');
    const [paymentType, setPaymentType] = useState('cash');
    const [paymentLoading, setPaymentLoading] = useState(false);
    const [myDebt, setMyDebt] = useState<number | null>(null);
    const [deleting, setDeleting] = useState(false);

    const eventId = id ? parseInt(id, 10) : null;

    useEffect(() => {
        if (!eventId || isNaN(eventId)) {
            setError('Неверный ID события');
            setLoading(false);
            return;
        }
        fetchEvent();
        fetchParticipants();
        fetchMyDebt();
    }, [id]);

    const fetchEvent = async () => {
        if (!eventId || isNaN(eventId)) return;
        
        try {
            const data = await eventService.getEvent(eventId);
            setEvent(data);
        } catch (err: any) {
            setError('Ошибка загрузки события');
        }
    };

    const fetchParticipants = async () => {
        if (!eventId || isNaN(eventId)) return;
        
        try {
            const data = await eventService.getParticipants(eventId);
            setParticipants(data);
        } catch (err: any) {
            console.error('Error fetching participants:', err);
        } finally {
            setLoading(false);
        }
    };

    const fetchMyDebt = async () => {
        if (!eventId || isNaN(eventId)) return;
        
        try {
            const data = await paymentService.getMyDebt(eventId);
            setMyDebt(data.remaining_debt);
        } catch (err: any) {
            console.error('Error fetching debt:', err);
        }
    };

    const handlePayment = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!paymentAmount || !eventId || isNaN(eventId)) return;

        setPaymentLoading(true);
        try {
            await paymentService.createPayment({
                event_id: eventId,
                amount: parseFloat(paymentAmount),
                payment_type: paymentType,
                comment: 'Через веб-интерфейс'
            });
            alert('Платеж успешно зачислен');
            setPaymentAmount('');
            fetchEvent();
            fetchParticipants();
            fetchMyDebt();
        } catch (err: any) {
            alert(err.response?.data?.message || 'Ошибка при создании платежа');
        } finally {
            setPaymentLoading(false);
        }
    };

    const handleDeleteEvent = async () => {
        const confirmed = window.confirm(
            'Вы уверены, что хотите удалить это событие?\n\n' +
            'Все данные о платежах и участниках будут безвозвратно удалены.'
        );
        
        if (!confirmed) return;
        
        if (!eventId || isNaN(eventId)) return;
        
        setDeleting(true);
        try {
            await eventService.deleteEvent(eventId);
            alert('Событие успешно удалено');
            navigate('/dashboard');
        } catch (err: any) {
            alert(err.response?.data?.error || 'Ошибка при удалении события');
            setDeleting(false);
        }
    };

    if (loading) return <div className="text-center">Загрузка...</div>;
    if (error) return <div className="error-message">{error}</div>;
    if (!event) return <div className="text-center">Событие не найдено</div>;

    const isCreator = event.created_by?.id === user?.id;

    return (
        <div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
                <button onClick={() => navigate('/dashboard')}>
                    ← Назад к событиям
                </button>
                
                {isCreator && (
                    <button 
                        onClick={handleDeleteEvent}
                        disabled={deleting}
                        style={{ 
                            backgroundColor: '#e74c3c',
                            color: 'white',
                            padding: '8px 16px'
                        }}
                    >
                        {deleting ? 'Удаление...' : 'Удалить событие'}
                    </button>
                )}
            </div>

            <div className="card">
                <h1>{event.title}</h1>
                <p style={{ color: '#666', margin: '10px 0' }}>{event.description || 'Нет описания'}</p>
                
                <div style={{ margin: '20px 0' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '10px' }}>
                        <span>Собрано: {event.total_collected} ₽</span>
                        <span>Нужно: {event.total_amount} ₽</span>
                    </div>
                    <div style={{
                        width: '100%',
                        height: '10px',
                        backgroundColor: '#ecf0f1',
                        borderRadius: '5px',
                        overflow: 'hidden'
                    }}>
                        <div style={{
                            width: `${event.progress}%`,
                            height: '100%',
                            backgroundColor: '#3498db'
                        }} />
                    </div>
                </div>

                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '20px', marginTop: '20px' }}>
                    <div>
                        <strong>Дедлайн:</strong> {new Date(event.due_date).toLocaleDateString()}
                    </div>
                    <div>
                        <strong>Статус:</strong> {
                            event.status === 'active' ? 'Активен' :
                            event.status === 'completed' ? 'Завершен' : 'Отменен'
                        }
                    </div>
                    <div>
                        <strong>Создатель:</strong> {event.created_by?.username || 'Не указан'}
                    </div>
                    {myDebt !== null && (
                        <div>
                            <strong>Ваш долг:</strong> {myDebt > 0 ? `${myDebt} ₽` : 'Вы всё заплатили!'}
                        </div>
                    )}
                </div>
            </div>

            <div className="card">
                <h3>Участники события</h3>
                {participants.length === 0 ? (
                    <p>Нет участников</p>
                ) : (
                    <table style={{ width: '100%', borderCollapse: 'collapse' }}>
                        <thead>
                            <tr style={{ borderBottom: '1px solid #ddd' }}>
                                <th style={{ textAlign: 'left', padding: '10px' }}>Участник</th>
                                <th style={{ textAlign: 'left', padding: '10px' }}>Доля (₽)</th>
                                <th style={{ textAlign: 'left', padding: '10px' }}>Заплатил (₽)</th>
                                <th style={{ textAlign: 'left', padding: '10px' }}>Долг (₽)</th>
                            </tr>
                        </thead>
                        <tbody>
                            {participants.map((p) => (
                                <tr key={p.id} style={{ borderBottom: '1px solid #eee' }}>
                                    <td style={{ padding: '10px' }}>
                                        {p.full_name || p.user.username}
                                        {p.user.id === event.created_by?.id && (
                                            <span style={{ 
                                                marginLeft: '8px', 
                                                fontSize: '11px', 
                                                backgroundColor: '#3498db', 
                                                color: 'white', 
                                                padding: '2px 6px', 
                                                borderRadius: '3px' 
                                            }}>
                                                Создатель
                                            </span>
                                        )}
                                        {p.user.id === user?.id && (
                                            <span style={{ 
                                                marginLeft: '8px', 
                                                fontSize: '11px', 
                                                backgroundColor: '#27ae60', 
                                                color: 'white', 
                                                padding: '2px 6px', 
                                                borderRadius: '3px' 
                                            }}>
                                                Вы
                                            </span>
                                        )}
                                    </td>
                                    <td style={{ padding: '10px' }}>{p.share_amount} ₽</td>
                                    <td style={{ padding: '10px' }}>{p.paid_amount} ₽</td>
                                    <td style={{ 
                                        padding: '10px',
                                        color: p.debt > 0 ? '#e74c3c' : '#27ae60',
                                        fontWeight: p.debt > 0 ? 'bold' : 'normal'
                                    }}>
                                        {p.debt > 0 ? `${p.debt} ₽` : 'Оплачено'}
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                )}
            </div>

            {event.status === 'active' && (
                <div className="card">
                    <h3>Внести платеж</h3>
                    <form onSubmit={handlePayment}>
                        <div>
                            <label>Сумма (₽)</label>
                            <input
                                type="number"
                                value={paymentAmount}
                                onChange={(e) => setPaymentAmount(e.target.value)}
                                required
                                min="0.01"
                                step="0.01"
                            />
                        </div>
                        <div>
                            <label>Способ оплаты</label>
                            <select value={paymentType} onChange={(e) => setPaymentType(e.target.value)}>
                                <option value="cash">Наличные</option>
                                <option value="card">Карта</option>
                                <option value="transfer">Перевод</option>
                            </select>
                        </div>
                        <button type="submit" disabled={paymentLoading}>
                            {paymentLoading ? 'Обработка...' : 'Внести платеж'}
                        </button>
                    </form>
                </div>
            )}

            {isCreator && <InviteLink eventId={event.id} isCreator={true} />}
        </div>
    );
};

export default EventDetailPage;