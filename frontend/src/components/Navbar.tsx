import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import './Navbar.css';

const Navbar: React.FC = () => {
    const { user, logout } = useAuth();
    const navigate = useNavigate();

    const handleLogout = async () => {
        await logout();
        navigate('/login');
    };

    return (
        <nav className="navbar">
            <div className="navbar-container">
                <Link to="/dashboard" className="navbar-brand">
                    Collector
                </Link>
                <div className="navbar-menu">
                    <Link to="/dashboard" className="nav-link">События</Link>
                    <Link to="/create-event" className="nav-link">Создать событие</Link>
                    <div className="navbar-user">
                        <span className="user-name">{user?.username}</span>
                        <button onClick={handleLogout} className="logout-btn">Выйти</button>
                    </div>
                </div>
            </div>
        </nav>
    );
};

export default Navbar;