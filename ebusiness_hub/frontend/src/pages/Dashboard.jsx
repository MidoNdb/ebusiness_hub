import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import api from '../api/axios';

export default function Dashboard() {
    const { user, logout } = useAuth();
    const navigate = useNavigate();
    const [entreprises, setEntreprises] = useState([]);
    const [opportunites, setOpportunites] = useState([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        Promise.all([
            api.get('/entreprises/'),
            api.get('/opportunites/'),
        ]).then(([e, o]) => {
            setEntreprises(e.data);
            setOpportunites(o.data);
        }).finally(() => setLoading(false));
    }, []);

    const handleLogout = () => {
        logout();
        navigate('/login');
    };

    const handleValider = async (id) => {
        await api.post(`/entreprises/${id}/valider/`);
        setEntreprises((prev) =>
            prev.map((e) => e.id === id ? { ...e, statut: 'VALIDEE' } : e)
        );
    };

    const handleRejeter = async (id) => {
        await api.post(`/entreprises/${id}/rejeter/`);
        setEntreprises((prev) =>
            prev.map((e) => e.id === id ? { ...e, statut: 'REJETEE' } : e)
        );
    };

    const statut_color = {
        EN_ATTENTE: '#d69e2e',
        VALIDEE: '#38a169',
        REJETEE: '#e53e3e',
    };

    return (
        <div style={styles.page}>
            <header style={styles.header}>
                <h1 style={styles.logo}>NationConnect</h1>
                <div style={styles.userInfo}>
                    <span>{user?.username} ({user?.role})</span>
                    <button style={styles.logoutBtn} onClick={handleLogout}>Deconnexion</button>
                </div>
            </header>

            <main style={styles.main}>
                {loading ? (
                    <p>Chargement...</p>
                ) : (
                    <>
                        <section style={styles.section}>
                            <div style={styles.sectionHeader}>
                                <h2>Entreprises</h2>
                                {user?.role === 'ENTREPRENEUR' && (
                                    <button
                                        style={styles.addBtn}
                                        onClick={() => navigate('/entreprises/creer')}
                                    >
                                        + Nouvelle entreprise
                                    </button>
                                )}
                            </div>
                            {entreprises.length === 0 ? (
                                <p style={styles.empty}>Aucune entreprise disponible.</p>
                            ) : (
                                <div style={styles.grid}>
                                    {entreprises.map((e) => (
                                        <div key={e.id} style={styles.card}>
                                            <div style={styles.cardTop}>
                                                <h3 style={styles.cardTitle}>{e.nom_social}</h3>
                                                <span style={{
                                                    ...styles.badge,
                                                    background: statut_color[e.statut] || '#718096',
                                                }}>
                                                    {e.statut}
                                                </span>
                                            </div>
                                            <p style={styles.cardInfo}>RC : {e.numero_rc}</p>
                                            <p style={styles.cardInfo}>Secteur : {e.secteur_activite}</p>
                                            <p style={styles.cardInfo}>Capital : {e.capital} MRU</p>
                                            {user?.role === 'AGENT' && e.statut === 'EN_ATTENTE' && (
                                                <div style={styles.actions}>
                                                    <button
                                                        style={styles.validateBtn}
                                                        onClick={() => handleValider(e.id)}
                                                    >
                                                        Valider
                                                    </button>
                                                    <button
                                                        style={styles.rejectBtn}
                                                        onClick={() => handleRejeter(e.id)}
                                                    >
                                                        Rejeter
                                                    </button>
                                                </div>
                                            )}
                                        </div>
                                    ))}
                                </div>
                            )}
                        </section>

                        <section style={styles.section}>
                            <div style={styles.sectionHeader}>
                                <h2>Opportunites d'investissement</h2>
                                {user?.role === 'ENTREPRENEUR' && (
                                    <button
                                        style={styles.addBtn}
                                        onClick={() => navigate('/opportunites/creer')}
                                    >
                                        + Nouvelle opportunite
                                    </button>
                                )}
                            </div>
                            {opportunites.length === 0 ? (
                                <p style={styles.empty}>Aucune opportunite disponible.</p>
                            ) : (
                                <div style={styles.grid}>
                                    {opportunites.map((o) => (
                                        <div key={o.id} style={styles.card}>
                                            <h3 style={styles.cardTitle}>{o.titre_projet}</h3>
                                            <p style={styles.cardInfo}>{o.description}</p>
                                            <p style={styles.cardInfo}>
                                                Montant : {o.montant_recherche} MRU
                                            </p>
                                            <span style={{
                                                ...styles.badge,
                                                background: o.statut_offre === 'OUVERTE' ? '#38a169' : '#718096',
                                            }}>
                                                {o.statut_offre}
                                            </span>
                                        </div>
                                    ))}
                                </div>
                            )}
                        </section>
                    </>
                )}
            </main>
        </div>
    );
}

const styles = {
    page: { minHeight: '100vh', background: '#f0f4f8' },
    header: {
        display: 'flex', justifyContent: 'space-between', alignItems: 'center',
        padding: '1rem 2rem', background: '#1a365d', color: '#fff',
    },
    logo: { margin: 0, fontSize: '1.4rem' },
    userInfo: { display: 'flex', alignItems: 'center', gap: '1rem' },
    logoutBtn: {
        padding: '0.4rem 1rem', background: 'transparent',
        border: '1px solid #fff', color: '#fff', borderRadius: '6px', cursor: 'pointer',
    },
    main: { padding: '2rem' },
    section: { marginBottom: '2.5rem' },
    sectionHeader: { display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' },
    addBtn: {
        padding: '0.5rem 1.2rem', background: '#2b6cb0',
        color: '#fff', border: 'none', borderRadius: '6px', cursor: 'pointer',
    },
    grid: { display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(280px, 1fr))', gap: '1rem' },
    card: {
        background: '#fff', padding: '1.2rem', borderRadius: '10px',
        boxShadow: '0 2px 8px rgba(0,0,0,0.08)',
    },
    cardTop: { display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '0.5rem' },
    cardTitle: { margin: 0, color: '#1a365d', fontSize: '1rem' },
    cardInfo: { margin: '0.3rem 0', color: '#4a5568', fontSize: '0.9rem' },
    badge: {
        padding: '0.2rem 0.6rem', borderRadius: '20px',
        color: '#fff', fontSize: '0.75rem', fontWeight: 700, whiteSpace: 'nowrap',
    },
    actions: { display: 'flex', gap: '0.5rem', marginTop: '0.8rem' },
    validateBtn: {
        padding: '0.4rem 0.8rem', background: '#38a169',
        color: '#fff', border: 'none', borderRadius: '6px', cursor: 'pointer',
    },
    rejectBtn: {
        padding: '0.4rem 0.8rem', background: '#e53e3e',
        color: '#fff', border: 'none', borderRadius: '6px', cursor: 'pointer',
    },
    empty: { color: '#718096' },
};