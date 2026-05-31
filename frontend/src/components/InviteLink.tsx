import React, { useState, useEffect } from 'react';
import { inviteService, Invite } from '../services/invite';

interface InviteLinkProps {
    eventId: number;
    isCreator: boolean;
}

const InviteLink: React.FC<InviteLinkProps> = ({ eventId, isCreator }) => {
    const [invite, setInvite] = useState<Invite | null>(null);
    const [loading, setLoading] = useState(true);
    const [copied, setCopied] = useState(false);

    useEffect(() => {
        if (isCreator) {
            fetchInvite();
        }
    }, [eventId, isCreator]);

    const fetchInvite = async () => {
        setLoading(true);
        try {
            const invites = await inviteService.getInvites(eventId);
            if (invites && invites.length > 0) {
                setInvite(invites[0]);
            }
        } catch (error) {
            console.error('Error fetching invite:', error);
        } finally {
            setLoading(false);
        }
    };

    const copyToClipboard = () => {
        if (invite?.invite_url) {
            navigator.clipboard.writeText(invite.invite_url);
            setCopied(true);
            setTimeout(() => setCopied(false), 2000);
        }
    };

    if (!isCreator) return null;

    if (loading) {
        return (
            <div className="card">
                <h3>Приглашение участников</h3>
                <p>Загрузка ссылки...</p>
            </div>
        );
    }

    return (
        <div className="card">
            <h3>Приглашение участников</h3>
            <p>Отправьте эту ссылку другим пользователям. Перейдя по ней, они присоединятся к событию.</p>
            
            {invite && (
                <div style={{ 
                    marginTop: '15px', 
                    padding: '15px', 
                    backgroundColor: '#f8f9fa', 
                    borderRadius: '8px',
                    border: '1px solid #dee2e6'
                }}>
                    <div style={{ display: 'flex', gap: '10px', alignItems: 'center' }}>
                        <code style={{ 
                            flex: 1, 
                            padding: '10px', 
                            backgroundColor: '#fff', 
                            borderRadius: '4px',
                            wordBreak: 'break-all',
                            fontSize: '14px'
                        }}>
                            {invite.invite_url}
                        </code>
                        <button 
                            onClick={copyToClipboard}
                            style={{
                                padding: '8px 16px',
                                backgroundColor: copied ? '#27ae60' : '#3498db',
                                color: 'white'
                            }}
                        >
                            {copied ? 'Скопировано!' : 'Копировать'}
                        </button>
                    </div>
                    <p style={{ fontSize: '12px', color: '#666', marginTop: '10px' }}>
                        Ссылка действительна бессрочно. Любой, у кого есть эта ссылка, сможет присоединиться к событию.
                    </p>
                </div>
            )}
        </div>
    );
};

export default InviteLink;