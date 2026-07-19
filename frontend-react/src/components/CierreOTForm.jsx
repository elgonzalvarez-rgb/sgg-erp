import { useState } from 'react';
import { cerrarOT } from '../services/ordenTrabajoApi';

/**
 * Componente para el cierre técnico de una OT
 * Valida campos y envía los datos al backend
 */
export default function CierreOTForm({ ordenId, onClose, onSuccess }) {
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);
    const [formData, setFormData] = useState({
        cierre_resultado: '',
        cierre_trabajo_realizado: '',
        cierre_recomendaciones: '',
        cierre_pendientes: '',
        cierre_recibido_por: ''
    });

    const resultadosPermitidos = ['Operativo', 'En Reparación', 'Pendiente', 'Devuelto'];

    const handleChange = (e) => {
        const { name, value } = e.target;
        setFormData(prev => ({
            ...prev,
            [name]: value
        }));
        setError(null); // Limpiar error al editar
    };

    const validarLocalmente = () => {
        // Validar resultado
        if (!formData.cierre_resultado) {
            setError('Selecciona un resultado');
            return false;
        }

        // Validar campos no vacíos
        const camposRequeridos = [
            'cierre_trabajo_realizado',
            'cierre_recomendaciones',
            'cierre_pendientes',
            'cierre_recibido_por'
        ];

        for (let campo of camposRequeridos) {
            if (!formData[campo] || formData[campo].trim().length < 3) {
                setError(`${campo.replace('cierre_', '')}: mínimo 3 caracteres`);
                return false;
            }
        }

        return true;
    };

    const handleSubmit = async (e) => {
        e.preventDefault();

        // Validar localmente primero
        if (!validarLocalmente()) {
            return;
        }

        setLoading(true);
        setError(null);

        try {
            await cerrarOT(ordenId, formData);
            
            // Mostrar éxito
            alert('OT cerrada exitosamente');
            
            // Callback de éxito
            if (onSuccess) {
                onSuccess();
            }

            // Cerrar modal/formulario
            if (onClose) {
                onClose();
            }
        } catch (err) {
            // Capturar error del backend
            const mensajeError = err.response?.data?.detail || 'Error al cerrar la OT';
            setError(mensajeError);
            console.error('Error:', err);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="cierre-ot-form">
            <h3>Cierre Técnico de OT #{ordenId}</h3>

            {error && (
                <div className="alert alert-danger" role="alert">
                    {error}
                </div>
            )}

            <form onSubmit={handleSubmit}>
                {/* Resultado */}
                <div className="mb-3">
                    <label htmlFor="cierre_resultado" className="form-label">
                        Resultado <span style={{ color: 'red' }}>*</span>
                    </label>
                    <select
                        id="cierre_resultado"
                        name="cierre_resultado"
                        className="form-select"
                        value={formData.cierre_resultado}
                        onChange={handleChange}
                        required
                    >
                        <option value="">Selecciona un resultado</option>
                        {resultadosPermitidos.map(resultado => (
                            <option key={resultado} value={resultado}>
                                {resultado}
                            </option>
                        ))}
                    </select>
                </div>

                {/* Trabajo Realizado */}
                <div className="mb-3">
                    <label htmlFor="cierre_trabajo_realizado" className="form-label">
                        Trabajo Realizado <span style={{ color: 'red' }}>*</span>
                    </label>
                    <textarea
                        id="cierre_trabajo_realizado"
                        name="cierre_trabajo_realizado"
                        className="form-control"
                        rows="3"
                        placeholder="Describe el trabajo realizado"
                        value={formData.cierre_trabajo_realizado}
                        onChange={handleChange}
                        required
                    />
                </div>

                {/* Recomendaciones */}
                <div className="mb-3">
                    <label htmlFor="cierre_recomendaciones" className="form-label">
                        Recomendaciones <span style={{ color: 'red' }}>*</span>
                    </label>
                    <textarea
                        id="cierre_recomendaciones"
                        name="cierre_recomendaciones"
                        className="form-control"
                        rows="2"
                        placeholder="Recomendaciones para el cliente"
                        value={formData.cierre_recomendaciones}
                        onChange={handleChange}
                        required
                    />
                </div>

                {/* Pendientes */}
                <div className="mb-3">
                    <label htmlFor="cierre_pendientes" className="form-label">
                        Pendientes/Restricciones <span style={{ color: 'red' }}>*</span>
                    </label>
                    <textarea
                        id="cierre_pendientes"
                        name="cierre_pendientes"
                        className="form-control"
                        rows="2"
                        placeholder="Tareas pendientes o restricciones"
                        value={formData.cierre_pendientes}
                        onChange={handleChange}
                        required
                    />
                </div>

                {/* Recibido Por */}
                <div className="mb-3">
                    <label htmlFor="cierre_recibido_por" className="form-label">
                        Recibido Por <span style={{ color: 'red' }}>*</span>
                    </label>
                    <input
                        type="text"
                        id="cierre_recibido_por"
                        name="cierre_recibido_por"
                        className="form-control"
                        placeholder="Nombre del técnico"
                        value={formData.cierre_recibido_por}
                        onChange={handleChange}
                        required
                    />
                </div>

                {/* Botones */}
                <div className="d-flex gap-2">
                    <button
                        type="submit"
                        className="btn btn-success"
                        disabled={loading}
                    >
                        {loading ? 'Guardando...' : 'Cerrar OT'}
                    </button>
                    <button
                        type="button"
                        className="btn btn-secondary"
                        onClick={onClose}
                        disabled={loading}
                    >
                        Cancelar
                    </button>
                </div>
            </form>
        </div>
    );
}
