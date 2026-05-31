import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';

const RegisterPage: React.FC = () => {
    const [formData, setFormData] = useState({
        username: '',
        email: '',
        password: '',
        password2: '',
        first_name: '',
        last_name: '',
        phone: '',
    });
    const [error, setError] = useState('');
    const [fieldErrors, setFieldErrors] = useState<Record<string, string>>({});
    const [loading, setLoading] = useState(false);
    const { register } = useAuth();
    const navigate = useNavigate();

    const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
        setFormData({
            ...formData,
            [e.target.name]: e.target.value,
        });
        if (fieldErrors[e.target.name]) {
            setFieldErrors({ ...fieldErrors, [e.target.name]: '' });
        }
    };

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setError('');
        setFieldErrors({});
        setLoading(true);

        if (formData.password !== formData.password2) {
            setError('Пароли не совпадают');
            setLoading(false);
            return;
        }

        try {
            await register(formData);
            navigate('/dashboard');
        } catch (err: any) {
            const errorMsg = err.message;
            
            if (errorMsg.includes('username')) {
                setFieldErrors(prev => ({ ...prev, username: 'Пользователь с таким именем уже существует' }));
            }
            if (errorMsg.includes('email')) {
                setFieldErrors(prev => ({ ...prev, email: 'Email уже используется или неверный формат' }));
            }
            
            setError(errorMsg);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="register-container">
            <div className="card" style={{ maxWidth: '500px', margin: '50px auto' }}>
                <h2 className="text-center mb-20">Регистрация</h2>
                <form onSubmit={handleSubmit}>
                    {error && <div className="error-message">{error}</div>}

                    <label>Имя пользователя *</label>
                    <input
                        type="text"
                        name="username"
                        value={formData.username}
                        onChange={handleChange}
                        required
                        style={{ borderColor: fieldErrors.username ? '#e74c3c' : '' }}
                    />
                    {fieldErrors.username && <small style={{ color: '#e74c3c' }}>{fieldErrors.username}</small>}

                    <label>Email *</label>
                    <input
                        type="email"
                        name="email"
                        value={formData.email}
                        onChange={handleChange}
                        required
                        style={{ borderColor: fieldErrors.email ? '#e74c3c' : '' }}
                    />
                    {fieldErrors.email && <small style={{ color: '#e74c3c' }}>{fieldErrors.email}</small>}

                    <label>Имя</label>
                    <input
                        type="text"
                        name="first_name"
                        value={formData.first_name}
                        onChange={handleChange}
                    />

                    <label>Фамилия</label>
                    <input
                        type="text"
                        name="last_name"
                        value={formData.last_name}
                        onChange={handleChange}
                    />

                    <label>Телефон</label>
                    <input
                        type="tel"
                        name="phone"
                        value={formData.phone}
                        onChange={handleChange}
                        placeholder="+7XXXXXXXXXX"
                    />

                    <label>Пароль *</label>
                    <input
                        type="password"
                        name="password"
                        value={formData.password}
                        onChange={handleChange}
                        required
                        style={{ borderColor: fieldErrors.password ? '#e74c3c' : '' }}
                    />
                    <small>Минимум 1 символ</small>

                    <label>Подтверждение пароля *</label>
                    <input
                        type="password"
                        name="password2"
                        value={formData.password2}
                        onChange={handleChange}
                        required
                    />

                    <button type="submit" disabled={loading} style={{ width: '100%', marginTop: '20px' }}>
                        {loading ? 'Регистрация...' : 'Зарегистрироваться'}
                    </button>
                </form>

                <div className="text-center mt-20">
                    <Link to="/login">Уже есть аккаунт? Войти</Link>
                </div>
            </div>
        </div>
    );
};

export default RegisterPage;