import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../api/axios';

function Field({ name, label, type = 'text', value, onChange, error }) {
    return (
        <div style={styles.field}>
            <label style={styles.label}>{label}</label>
            <input
                style={styles.input}
                type={type}
                name={name}
                value={value}
                onChange={onChange}
                required
            />
            {error && <p style={styles.error}>{error}</p>}
        </div>
    );
}

export default function Register() {
    const navigate = useNavigate();
    const [form, setForm] = useState({
        username: '', email: '', password: '', password2: '',
        tel: '', nin: '', role: 'ENTREPRENEUR',
    });
    const [errors, setErrors] = useState({});
    const [loading, setLoading] = useState(false);

    const handle = (e) => setForm({ ...form, [e.target.name]: e.target.value });

    const handleSubmit = async (e) => {
        e.preventDefault();
        setLoading(true);
        setErrors({});
        try {
            await api.post('/auth/register/', form);
            navigate('/login');
        } catch (err) {
            setErrors(err.response?.data || { detail: 'Erreur lors de l inscription.' });
        } finally {
            setLoading(false);
        }
    };

    return (
        <div style={styles.container}>
            <div style={styles.card}>
                <h2 style={styles.title}>Inscription</h2>
                <form onSubmit={handleSubmit}>
                    <Field name="username" label="Nom d'utilisateur" value={form.username} onChange={handle} error={errors.username} />
                    <Field name="email" label="Email" type="email" value={form.email} onChange={handle} error={errors.email} />
                    <Field name="nin" label="Numero d'Identite National (NIN)" value={form.nin} onChange={handle} error={errors.nin} />
                    <Field name="tel" label="Telephone" value={form.tel} onChange={handle} error={errors.tel} />
                    <div style={styles.field}>
                        <label style={styles.label}>Role</label>
                        <select style={styles.input} name="role" value={form.role} onChange={handle}>
                            <option value="ENTREPRENEUR">Entrepreneur</option>
                            <option value="INVESTISSEUR">Investisseur</option>
                        </select>
                    </div>
                    <Field name="password" label="Mot de passe" type="password" value={form.password} onChange={handle} error={errors.password} />
                    <Field name="password2" label="Confirmer mot de passe" type="password" value={form.password2} onChange={handle} error={errors.password2} />
                    {errors.detail && <p style={styles.error}>{errors.detail}</p>}
                    <button style={styles.button} type="submit" disabled={loading}>
                        {loading ? 'Inscription...' : "S'inscrire"}
                    </button>
                </form>
                <p style={styles.link}>
                    Deja un compte ? <a href="/login">Se connecter</a>
                </p>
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
        background: '#fff', padding: '2.5rem', borderRadius: '12px',
        boxShadow: '0 4px 20px rgba(0,0,0,0.1)', width: '100%', maxWidth: '440px',
    },
    title: { textAlign: 'center', color: '#1a365d', marginBottom: '1.5rem' },
    field: { marginBottom: '1rem' },
    label: { display: 'block', marginBottom: '0.4rem', color: '#4a5568', fontWeight: 600 },
    input: {
        width: '100%', padding: '0.6rem 0.8rem', border: '1px solid #cbd5e0',
        borderRadius: '6px', fontSize: '1rem', boxSizing: 'border-box',
    },
    button: {
        width: '100%', padding: '0.75rem', background: '#2b6cb0',
        color: '#fff', border: 'none', borderRadius: '6px',
        fontSize: '1rem', cursor: 'pointer', marginTop: '0.5rem',
    },
    error: { color: '#e53e3e', fontSize: '0.85rem', margin: '0.2rem 0 0' },
    link: { textAlign: 'center', marginTop: '1rem', color: '#718096' },
};