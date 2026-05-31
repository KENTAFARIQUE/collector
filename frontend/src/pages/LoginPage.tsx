import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';

const LoginPage: React.FC = () => {
    const [username, setUsername] = useState('');
    const [password, setPassword] = useState('');
    const [error, setError] = useState('');
    const [loading, setLoading] = useState(false);
    const { login } = useAuth();
    const navigate = useNavigate();

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setError('');
        setLoading(true);

        try {
            await login(username, password);
            navigate('/dashboard');
        } catch (err: any) {
            setError(err.message || 'Ошибка входа');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="login-container">
            <div className="card" style={{ maxWidth: '400px', margin: '100px auto' }}>
                <h2 className="text-center mb-20">Вход в Collector</h2>
                <form onSubmit={handleSubmit}>
                    {error && <div className="error-message">{error}</div>}
                    
                    <label>Имя пользователя</label>
                    <input
                        type="text"
                        value={username}
                        onChange={(e) => setUsername(e.target.value)}
                        required
                        placeholder="Введите имя пользователя"
                    />

                    <label>Пароль</label>
                    <input
                        type="password"
                        value={password}
                        onChange={(e) => setPassword(e.target.value)}
                        required
                        placeholder="Введите пароль"
                    />

                    <button type="submit" disabled={loading} style={{ width: '100%' }}>
                        {loading ? 'Вход...' : 'Войти'}
                    </button>
                </form>
                
                <div className="text-center mt-20">
                    <Link to="/register">Нет аккаунта? Зарегистрироваться</Link>
                </div>
            </div>
        </div>
    );
};

export default LoginPage;