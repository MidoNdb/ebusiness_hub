import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../api/axios';

export default function CreerOpportunite() {
    const navigate = useNavigate();
    const [form, setForm] = useState({
        titre_projet: '', description: '', montant_recherche: '', entreprise: '',
    });
    const [entreprises, setEntreprises] = useState([]);
    const [errors, setErrors] = useState({});
    const [loading, setLoading] = useState(false);

    useEffect(() => {
        api.get('/entreprises/').then((res) => setEntreprises(res.data));
    }, []);

    const handle = (e) => setForm({ ...form, [e.target.name]: e.target.value });

    const handleSubmit = async (e) => {
        e.preventDefault();
        setLoading(true);
        setErrors({});
        try {
            await api.post('/opportunites/', form);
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
                    <h2 style={styles.title}>Nouvelle opportunite</h2>
                </div>
                <form onSubmit={handleSubmit}>
                    <div style={styles.field}>
                        <label style={styles.label}>Entreprise</label>
                        <select style={styles.input} name="entreprise" value={form.entreprise} onChange={handle} required>
                            <option value="">-- Selectionner --</option>
                            {entreprises.map((e) => (
                                <option key={e.id} value={e.id}>{e.nom_social}</option>
                            ))}
                        </select>
                        {errors.entreprise && <p style={styles.error}>{errors.entreprise}</p>}
                    </div>
                    <div style={styles.field}>
                        <label style={styles.label}>Titre du projet</label>
                        <input style={styles.input} type="text" name="titre_projet" value={form.titre_projet} onChange={handle} required />
                        {errors.titre_projet && <p style={styles.error}>{errors.titre_projet}</p>}
                    </div>
                    <div style={styles.field}>
                        <label style={styles.label}>Description</label>
                        <textarea
                            style={{ ...styles.input, height: '100px', resize: 'vertical' }}
                            name="description"
                            value={form.description}
                            onChange={handle}
                            required
                        />
                        {errors.description && <p style={styles.error}>{errors.description}</p>}
                    </div>
                    <div style={styles.field}>
                        <label style={styles.label}>Montant recherche (MRU)</label>
                        <input style={styles.input} type="number" name="montant_recherche" value={form.montant_recherche} onChange={handle} required />
                        {errors.montant_recherche && <p style={styles.error}>{errors.montant_recherche}</p>}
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