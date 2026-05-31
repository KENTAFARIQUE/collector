import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './contexts/AuthContext';
import './App.css';
import LoginPage from './pages/LoginPage';
import RegisterPage from './pages/RegisterPage';
import DashboardPage from './pages/DashboardPage';
import EventDetailPage from './pages/EventDetailPage';
import CreateEventPage from './pages/CreateEventPage';
import Navbar from './components/Navbar';
import JoinEventPage from './pages/JoinEventPage';

const AppContent: React.FC = () => {
    const { isAuthenticated, loading } = useAuth();

    if (loading) {
        return <div className="text-center" style={{ marginTop: '50px' }}>Загрузка...</div>;
    }

    return (
        <div className="App">
            {isAuthenticated && <Navbar />}
            <div className="container">
                <Routes>
                    <Route path="/login" element={!isAuthenticated ? <LoginPage /> : <Navigate to="/dashboard" />} />
                    <Route path="/register" element={!isAuthenticated ? <RegisterPage /> : <Navigate to="/dashboard" />} />
                    <Route path="/dashboard" element={isAuthenticated ? <DashboardPage /> : <Navigate to="/login" />} />
                    <Route path="/events/:id" element={isAuthenticated ? <EventDetailPage /> : <Navigate to="/login" />} />
                    <Route path="/create-event" element={isAuthenticated ? <CreateEventPage /> : <Navigate to="/login" />} />
                    <Route path="/" element={<Navigate to="/dashboard" />} />
                    <Route path="/join/:code" element={<JoinEventPage />} />
                </Routes>
            </div>
        </div>
    );
};

function App() {
    return (
        <Router>
            <AuthProvider>
                <AppContent />
            </AuthProvider>
        </Router>
    );
}

export default App;