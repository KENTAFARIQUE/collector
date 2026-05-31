import React, { useState, useEffect, useRef } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { inviteService } from '../services/invite';
import { useAuth } from '../contexts/AuthContext';

const JoinEventPage: React.FC = () => {
    const { code } = useParams<{ code: string }>();
    const navigate = useNavigate();
    const { isAuthenticated } = useAuth();
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');
    const [success, setSuccess] = useState(false);
    const [alreadyParticipant, setAlreadyParticipant] = useState(false);
    const [eventInfo, setEventInfo] = useState<{ event_title: string; share_amount: number } | null>(null);
    const hasJoined = useRef(false);  // Флаг для предотвращения двойного вызова

    useEffect(() => {
        if (!isAuthenticated) {
            localStorage.setItem('pending_invite_code', code || '');
            navigate('/login');
            return;
        }

        const joinEvent = async () => {
            if (!code || hasJoined.current) return;  // Если уже вызывали - выходим
            hasJoined.current = true;  // Устанавливаем флаг
            
            setLoading(true);
            try {
                const result = await inviteService.joinByCode(code);
                
                if (result.status === 'already_participant') {
                    setAlreadyParticipant(true);
                    setEventInfo({
                        event_title: result.event_title,
                        share_amount: 0
                    });
                } else {
                    setEventInfo({
                        event_title: result.event_title,
                        share_amount: result.share_amount
                    });
                    setSuccess(true);
                }
                localStorage.removeItem('pending_invite_code');
            } catch (err: any) {
                setError(err.response?.data?.error || 'Ошибка при присоединении к событию');
            } finally {
                setLoading(false);
            }
        };

        joinEvent();
    }, [code, isAuthenticated, navigate]);

    if (loading) {
        return <div className="text-center">Присоединение к событию...</div>;
    }

    if (error) {
        return (
            <div className="card" style={{ maxWidth: '500px', margin: '100px auto', textAlign: 'center' }}>
                <h2>Ошибка</h2>
                <p style={{ color: '#e74c3c' }}>{error}</p>
                <button onClick={() => navigate('/dashboard')}>Перейти к моим событиям</button>
            </div>
        );
    }

    if (alreadyParticipant && eventInfo) {
        return (
            <div className="card" style={{ maxWidth: '500px', margin: '100px auto', textAlign: 'center' }}>
                <h2>Вы уже участник!</h2>
                <p>Вы уже присоединились к событию <strong>{eventInfo.event_title}</strong></p>
                <p>Вы можете просмотреть его в списке ваших событий.</p>
                <button onClick={() => navigate('/dashboard')} style={{ marginTop: '20px' }}>
                    Перейти к моим событиям
                </button>
            </div>
        );
    }

    if (success && eventInfo) {
        return (
            <div className="card" style={{ maxWidth: '500px', margin: '100px auto', textAlign: 'center' }}>
                <h2>Успешное присоединение!</h2>
                <p>Теперь вы участник события <strong>{eventInfo.event_title}</strong></p>
                <p>Ваша доля: <strong>{eventInfo.share_amount} ₽</strong></p>
                <button onClick={() => navigate('/dashboard')} style={{ marginTop: '20px' }}>
                    Перейти к моим событиям
                </button>
            </div>
        );
    }

    return null;
};

export default JoinEventPage;