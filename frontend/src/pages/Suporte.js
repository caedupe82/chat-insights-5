import React, { useState } from 'react';
import Layout from '../components/Layout';
import Card from '../components/Card';
import { supportAPI } from '../services/api';
import { useAuth } from '../context/AuthContext';
import { MessageCircle, Send, Mail } from 'lucide-react';

const Suporte = () => {
  const { user } = useAuth();
  const [formData, setFormData] = useState({
    subject: '',
    message: '',
    contact_email: user?.email || ''
  });
  const [loading, setLoading] = useState(false);
  const [success, setSuccess] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setSuccess(false);

    try {
      await supportAPI.sendMessage(formData);
      setSuccess(true);
      setFormData({
        subject: '',
        message: '',
        contact_email: user?.email || ''
      });
      alert('✅ Mensagem enviada com sucesso! Responderemos em até 24-48 horas.');
    } catch (error) {
      alert('❌ Erro ao enviar mensagem: ' + (error.response?.data?.detail || error.message));
    } finally {
      setLoading(false);
    }
  };

  return (
    <Layout>
      <div className="max-w-3xl mx-auto space-y-6">
        <div className="bg-white rounded-lg shadow-md p-6">
          <div className="flex items-center space-x-3 mb-2">
            <MessageCircle className="w-8 h-8 text-blue-600" />
            <h1 className="text-2xl font-bold text-gray-900">💬 Suporte</h1>
          </div>
          <p className="text-gray-600">
            Precisa de ajuda? Entre em contato conosco!
          </p>
        </div>

        <Card>
          <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-6">
            <p className="text-sm text-blue-800">
              🕒 <strong>Tempo de resposta:</strong> 24 a 48 horas úteis
            </p>
          </div>

          <form onSubmit={handleSubmit} className="space-y-6">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                E-mail para Contato *
              </label>
              <div className="relative">
                <Mail className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
                <input
                  type="email"
                  required
                  value={formData.contact_email}
                  onChange={(e) => setFormData({ ...formData, contact_email: e.target.value })}
                  className="w-full pl-10 pr-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  placeholder="seu@email.com"
                />
              </div>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Assunto *
              </label>
              <input
                type="text"
                required
                value={formData.subject}
                onChange={(e) => setFormData({ ...formData, subject: e.target.value })}
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                placeholder="Resumo do seu problema ou dúvida"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Mensagem *
              </label>
              <textarea
                required
                rows={6}
                value={formData.message}
                onChange={(e) => setFormData({ ...formData, message: e.target.value })}
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none"
                placeholder="Descreva detalhadamente seu problema ou dúvida..."
              />
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full bg-blue-600 text-white py-3 rounded-lg font-semibold hover:bg-blue-700 transition-colors disabled:bg-blue-400 disabled:cursor-not-allowed flex items-center justify-center space-x-2"
            >
              <Send className="w-5 h-5" />
              <span>{loading ? 'Enviando...' : 'Enviar Mensagem'}</span>
            </button>
          </form>
        </Card>

        <Card title="📞 Outras Formas de Contato">
          <div className="space-y-3 text-sm text-gray-600">
            <p>
              <strong>Email:</strong> suporte@bolaoclub.com
            </p>
            <p>
              <strong>Horário de atendimento:</strong> Segunda a Sexta, 9h às 18h
            </p>
          </div>
        </Card>
      </div>
    </Layout>
  );
};

export default Suporte;