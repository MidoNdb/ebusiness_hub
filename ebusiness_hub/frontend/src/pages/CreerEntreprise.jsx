import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../api/axios';

export default function CreerEntreprise() {
    const navigate = useNavigate();
    const [form, setForm] = useState({
        numero_rc: '', nom_social: '', forme_juridique: '',
        capital: '', secteur_activite: '', adresse_siege: '',
    });
    const [errors, setErrors] = useState({});
    const [loading, setLoading] = useState(false);

    const handle = (e) => setForm({ ...form, [e.target.name]: e.target.value });

    const handleSubmit = async (e) => {
        e.preventDefault();
        setLoading(true);
        setErrors({});
        try {
            await api.post('/entreprises/', form);
            navigate('/dashboard');
        } catch (err) {
            setErrors(err.response?.data || { detail: 'Erreur lors de la creation.' });
        } finally {
            setLoading(false);
        }
    };

    return (
        <div style={styles.container}>
            <div style={styles.card}>
                <div style={styles.cardHeader}>
                    <button style={styles.backBtn} onClick={() => navigate('/dashboard')}>
                        Retour
                    </button>
                    <h2 style={styles.title}>Creer une entreprise</h2>
                </div>
                <form onSubmit={handleSubmit}>
                    <div style={styles.field}>
                        <label style={styles.label}>Numero RC</label>
                        <input style={styles.input} type="text" name="numero_rc" value={form.numero_rc} onChange={handle} required />
                        {errors.numero_rc && <p style={styles.error}>{errors.numero_rc}</p>}
                    </div>
                    <div style={styles.field}>
                        <label style={styles.label}>Nom Social</label>
                        <input style={styles.input} type="text" name="nom_social" value={form.nom_social} onChange={handle} required />
                        {errors.nom_social && <p style={styles.error}>{errors.nom_social}</p>}
                    </div>
                    <div style={styles.field}>
                        <label style={styles.label}>Forme Juridique (ex: SARL, SA)</label>
                        <input style={styles.input} type="text" name="forme_juridique" value={form.forme_juridique} onChange={handle} required />
                        {errors.forme_juridique && <p style={styles.error}>{errors.forme_juridique}</p>}
                    </div>
                    <div style={styles.field}>
                        <label style={styles.label}>Capital (MRU)</label>
                        <input style={styles.input} type="number" name="capital" value={form.capital} onChange={handle} required />
                        {errors.capital && <p style={styles.error}>{errors.capital}</p>}
                    </div>
                    <div style={styles.field}>
                        <label style={styles.label}>Secteur d'Activite</label>
                        <input style={styles.input} type="text" name="secteur_activite" value={form.secteur_activite} onChange={handle} required />
                        {errors.secteur_activite && <p style={styles.error}>{errors.secteur_activite}</p>}
                    </div>
                    <div style={styles.field}>
                        <label style={styles.label}>Adresse du Siege</label>
                        <input style={styles.input} type="text" name="adresse_siege" value={form.adresse_siege} onChange={handle} required />
                        {errors.adresse_siege && <p style={styles.error}>{errors.adresse_siege}</p>}
                    </div>
                    {errors.detail && <p style={styles.error}>{errors.detail}</p>}
                    <button style={styles.button} type="submit" disabled={loading}>
                        {loading ? 'Creation...' : 'Creer'}
                    </button>
                </form>
            </div>
        </div>
    );
}

const styles = {
    container: {
        minHeight: '100vh', display: 'flex',
        alignItems: 'center', justifyContent: 'center', background: '#f0f4f8',
    },
    card: {
        background: '#fff', padding: '2rem', borderRadius: '12px',
        boxShadow: '0 4px 20px rgba(0,0,0,0.1)', width: '100%', maxWidth: '500px',
    },
    cardHeader: { display: 'flex', alignItems: 'center', gap: '1rem', marginBottom: '1.5rem' },
    backBtn: {
        padding: '0.4rem 1rem', background: '#e2e8f0',
        border: 'none', borderRadius: '6px', cursor: 'pointer',
    },
    title: { margin: 0, color: '#1a365d' },
    field: { marginBottom: '1rem' },
    label: { display: 'block', marginBottom: '0.4rem', color: '#4a5568', fontWeight: 600 },
    input: {
        width: '100%', padding: '0.6rem 0.8rem', border: '1px solid #cbd5e0',
        borderRadius: '6px', fontSize: '1rem', boxSizing: 'border-box',
    },
    button: {
        width: '100%', padding: '0.75rem', background: '#2b6cb0',
        color: '#fff', border: 'none', borderRadius: '6px',
        fontSize: '1rem', cursor: 'pointer',
    },
    error: { color: '#e53e3e', fontSize: '0.85rem', margin: '0.2rem 0 0' },
};