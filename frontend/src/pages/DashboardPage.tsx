import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { eventService } from '../services/event';
import { Event } from '../types';

const DashboardPage: React.FC = () => {
  const [events, setEvents] = useState<Event[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const navigate = useNavigate();

  useEffect(() => {
    fetchEvents();
  }, []);

  const fetchEvents = async () => {
    try {
      const data = await eventService.getEvents();
      setEvents(data);
    } catch (err: any) {
      setError('Ошибка загрузки событий');
    } finally {
      setLoading(false);
    }
  };

  const getStatusText = (status: string) => {
    switch (status) {
      case 'active': return 'Активен';
      case 'completed': return 'Завершен';
      case 'cancelled': return 'Отменен';
      default: return status;
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'active': return '#27ae60';
      case 'completed': return '#3498db';
      case 'cancelled': return '#e74c3c';
      default: return '#95a5a6';
    }
  };

  if (loading) {
    return <div className="text-center">Загрузка...</div>;
  }

  return (
    <div>
      <h1 className="mb-20">Мои события</h1>
      {error && <div className="error-message">{error}</div>}
      
      {events.length === 0 ? (
        <div className="card text-center">
          <p>У вас пока нет событий</p>
          <button onClick={() => navigate('/create-event')} className="mt-20">
            Создать событие
          </button>
        </div>
      ) : (
        <div className="grid">
          {events.map((event) => (
            <div
              key={event.id}
              className="card"
              style={{ cursor: 'pointer' }}
              onClick={() => navigate(`/events/${event.id}`)}
            >
              <h3>{event.title}</h3>
              <p style={{ color: '#666', fontSize: '14px', margin: '10px 0' }}>
                {event.description || 'Нет описания'}
              </p>
              
              <div style={{ margin: '10px 0' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '14px' }}>
                  <span>Собрано: {event.total_collected} ₽</span>
                  <span>Нужно: {event.total_amount} ₽</span>
                </div>
                <div style={{
                  width: '100%',
                  height: '8px',
                  backgroundColor: '#ecf0f1',
                  borderRadius: '4px',
                  marginTop: '5px',
                  overflow: 'hidden'
                }}>
                  <div style={{
                    width: `${event.progress}%`,
                    height: '100%',
                    backgroundColor: '#3498db',
                    transition: 'width 0.3s'
                  }} />
                </div>
              </div>
              
              <div style={{
                display: 'inline-block',
                padding: '3px 8px',
                borderRadius: '4px',
                fontSize: '12px',
                backgroundColor: getStatusColor(event.status),
                color: 'white'
              }}>
                {getStatusText(event.status)}
              </div>
              
              <div style={{ fontSize: '12px', color: '#999', marginTop: '10px' }}>
                Дедлайн: {new Date(event.due_date).toLocaleDateString()}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default DashboardPage;