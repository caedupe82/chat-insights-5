import React, { useState, useEffect } from 'react';
import Layout from '../components/Layout';
import Card from '../components/Card';
import LoadingSpinner from '../components/LoadingSpinner';
import { cyclesAPI, quotasAPI, paymentsAPI } from '../services/api';
import { CheckCircle, XCircle, Clock } from 'lucide-react';

const AdminDashboard = () => {
  const [loading, setLoading] = useState(true);
  const [pendingQuotas, setPendingQuotas] = useState([]);
  const [validatedQuotas, setValidatedQuotas] = useState([]);
  const [rejectedQuotas, setRejectedQuotas] = useState([]);
  const [rejectReason, setRejectReason] = useState({});
  const [processing, setProcessing] = useState({});
  const [searchPending, setSearchPending] = useState('');
  const [searchValidated, setSearchValidated] = useState('');
  const [searchRejected, setSearchRejected] = useState('');

  useEffect(() => {
    fetchPendingQuotas();
  }, []);

  const fetchPendingQuotas = async () => {
    try {
      setLoading(true);
      
      // Busca pagamentos pendentes que já têm upload
      const pendingResponse = await paymentsAPI.getPending();
      
      // Para cada pagamento, busca os dados da cota e usuário
      const enrichedPending = await Promise.all(
        pendingResponse.data.map(async (payment) => {
          const quotaResponse = await quotasAPI.getById(payment.quota_id);
          return {
            ...payment,
            quota: quotaResponse.data
          };
        })
      );
      
      setPendingQuotas(enrichedPending);
      
      // Busca todas as cotas validadas e recusadas do ciclo ativo
      const cyclesResponse = await cyclesAPI.getActive();
      const activeCycle = cyclesResponse.data;
      
      // Busca todas as cotas do ciclo (endpoint admin)
      try {
        const allQuotasResponse = await quotasAPI.getAllByCycle(activeCycle.id);
        const validatedQuotasData = allQuotasResponse.data.filter(q => q.payment_status === 'paid');
        const rejectedQuotasData = allQuotasResponse.data.filter(q => q.payment_status === 'rejected');
        
        // Busca todos os pagamentos para obter informações de recusa
        const allPaymentsResponse = await paymentsAPI.getMy(); // Será substituído por endpoint admin
        
        // Enriquecer cotas validadas
        const enrichedValidated = validatedQuotasData.map(quota => ({
          id: quota.id,
          quota_id: quota.id,
          user_nickname: quota.user_nickname || 'Desconhecido',
          user_email: quota.user_id,
          created_at: quota.purchase_date,
          quota: quota
        }));
        
        setValidatedQuotas(enrichedValidated);
        
        // Enriquecer cotas recusadas com informações de pagamento
        const enrichedRejected = await Promise.all(
          rejectedQuotasData.map(async (quota) => {
            try {
              // Busca o pagamento desta cota
              const payment = allPaymentsResponse.data.find(p => p.quota_id === quota.id);
              return {
                id: quota.id,
                quota_id: quota.id,
                user_nickname: quota.user_nickname || 'Desconhecido',
                user_email: quota.user_id,
                created_at: quota.purchase_date,
                rejected_at: payment?.validated_at || null,
                admin_notes: payment?.admin_notes || 'Sem motivo registrado',
                validated_by: payment?.validated_by || 'Desconhecido',
                quota: quota
              };
            } catch {
              return null;
            }
          })
        );
        
        setRejectedQuotas(enrichedRejected.filter(Boolean));
      } catch (error) {
        console.error('Erro ao buscar cotas:', error);
        setValidatedQuotas([]);
        setRejectedQuotas([]);
      }
    } catch (error) {
      console.error('Erro ao buscar cotas:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleValidate = async (paymentId, quotaId) => {
    if (!window.confirm('Confirma a validação desta cota?')) return;

    try {
      setProcessing({ ...processing, [paymentId]: true });
      await paymentsAPI.validate(paymentId, 'approved', '');
      alert('✅ Cota validada com sucesso!');
      await fetchPendingQuotas();
    } catch (error) {
      alert('❌ Erro ao validar cota: ' + (error.response?.data?.detail || error.message));
    } finally {
      setProcessing({ ...processing, [paymentId]: false });
    }
  };

  const handleReject = async (paymentId, quotaId) => {
    const reason = rejectReason[paymentId];
    
    if (!reason || reason.trim() === '') {
      alert('⚠️ Por favor, informe o motivo da recusa!');
      return;
    }

    if (!window.confirm('Confirma a recusa desta cota?')) return;

    try {
      setProcessing({ ...processing, [paymentId]: true });
      await paymentsAPI.validate(paymentId, 'rejected', reason);
      alert('✅ Cota recusada!');
      await fetchPendingQuotas();
    } catch (error) {
      alert('❌ Erro ao recusar cota: ' + (error.response?.data?.detail || error.message));
    } finally {
      setProcessing({ ...processing, [paymentId]: false });
    }
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleString('pt-BR');
  };

  // Filtrar cotas pendentes
  const filteredPending = pendingQuotas.filter(item => {
    const searchLower = searchPending.toLowerCase();
    return (
      item.user_nickname?.toLowerCase().includes(searchLower) ||
      item.user_email?.toLowerCase().includes(searchLower)
    );
  });

  // Filtrar cotas validadas
  const filteredValidated = validatedQuotas.filter(item => {
    const searchLower = searchValidated.toLowerCase();
    return (
      item.user_nickname?.toLowerCase().includes(searchLower) ||
      item.user_email?.toLowerCase().includes(searchLower)
    );
  });

  if (loading) {
    return (
      <Layout>
        <LoadingSpinner text="Carregando cotas pendentes..." />
      </Layout>
    );
  }

  return (
    <Layout>
      <div className="space-y-6">
        {/* Seção: Cotas Aguardando Validação */}
        <div className="bg-white rounded-lg shadow-md p-6">
          <h1 className="text-2xl font-bold text-gray-900 mb-4">
            🎫 Cotas Aguardando Validação
          </h1>
          <div className="flex items-center justify-between">
            <p className="text-gray-600">
              Total: {pendingQuotas.length} cota(s) pendente(s)
            </p>
            {/* Campo de Busca */}
            <input
              type="text"
              placeholder="Buscar por apelido ou email..."
              value={searchPending}
              onChange={(e) => setSearchPending(e.target.value)}
              className="w-80 px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
          </div>
        </div>

        {filteredPending.length === 0 ? (
          <Card>
            <div className="text-center py-8">
              <Clock className="w-16 h-16 text-gray-400 mx-auto mb-4" />
              <p className="text-gray-600">
                {searchPending ? 'Nenhuma cota encontrada com esse critério.' : 'Nenhuma cota aguardando validação.'}
              </p>
            </div>
          </Card>
        ) : (
          <div className="space-y-4">
            {filteredPending.map((item, index) => (
              <Card key={item.id}>
                <div className="grid grid-cols-12 gap-4 items-center">
                  {/* Sequência */}
                  <div className="col-span-1">
                    <div className="w-10 h-10 rounded-full bg-blue-100 text-blue-800 font-bold flex items-center justify-center">
                      #{index + 1}
                    </div>
                  </div>

                  {/* Data/Hora */}
                  <div className="col-span-2">
                    <p className="text-xs text-gray-500">Data/Hora</p>
                    <p className="text-sm font-medium text-gray-900">
                      {formatDate(item.created_at)}
                    </p>
                  </div>

                  {/* Usuário */}
                  <div className="col-span-2">
                    <p className="text-xs text-gray-500">Usuário</p>
                    <p className="text-sm font-semibold text-gray-900">
                      {item.user_nickname}
                    </p>
                    <p className="text-xs text-gray-600">{item.user_email}</p>
                  </div>

                  {/* Números */}
                  <div className="col-span-4">
                    <p className="text-xs text-gray-500 mb-1">20 Dezenas</p>
                    {item.quota.numbers && item.quota.numbers.length === 20 ? (
                      <p className="text-xs text-gray-700">
                        {item.quota.numbers.sort((a, b) => a - b).join(', ')}
                      </p>
                    ) : (
                      <p className="text-xs text-orange-600">
                        ⚠️ Números ainda não escolhidos
                      </p>
                    )}
                  </div>

                  {/* Ações */}
                  <div className="col-span-3 space-y-2">
                    {/* Botão Validar */}
                    <button
                      onClick={() => handleValidate(item.id, item.quota_id)}
                      disabled={processing[item.id]}
                      className="w-full bg-green-600 text-white px-4 py-2 rounded-lg text-sm font-medium hover:bg-green-700 transition-colors disabled:bg-gray-400 disabled:cursor-not-allowed flex items-center justify-center space-x-1"
                    >
                      <CheckCircle className="w-4 h-4" />
                      <span>Validar</span>
                    </button>

                    {/* Campo Motivo + Botão Recusar */}
                    <div className="space-y-1">
                      <input
                        type="text"
                        placeholder="Motivo da recusa..."
                        value={rejectReason[item.id] || ''}
                        onChange={(e) => setRejectReason({
                          ...rejectReason,
                          [item.id]: e.target.value
                        })}
                        className="w-full px-3 py-1 border border-gray-300 rounded text-xs focus:ring-2 focus:ring-red-500 focus:border-transparent"
                      />
                      <button
                        onClick={() => handleReject(item.id, item.quota_id)}
                        disabled={processing[item.id]}
                        className="w-full bg-red-600 text-white px-4 py-2 rounded-lg text-sm font-medium hover:bg-red-700 transition-colors disabled:bg-gray-400 disabled:cursor-not-allowed flex items-center justify-center space-x-1"
                      >
                        <XCircle className="w-4 h-4" />
                        <span>Recusar</span>
                      </button>
                    </div>
                  </div>
                </div>
              </Card>
            ))}
          </div>
        )}

        {/* Seção: Cotas Validadas */}
        <div className="bg-white rounded-lg shadow-md p-6 mt-8">
          <h1 className="text-2xl font-bold text-gray-900 mb-4">
            ✅ Cotas Validadas
          </h1>
          <div className="flex items-center justify-between">
            <p className="text-gray-600">
              Total: {validatedQuotas.length} cota(s) validada(s)
            </p>
            {/* Campo de Busca */}
            <input
              type="text"
              placeholder="Buscar por apelido ou email..."
              value={searchValidated}
              onChange={(e) => setSearchValidated(e.target.value)}
              className="w-80 px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent"
            />
          </div>
        </div>

        {filteredValidated.length === 0 ? (
          <Card>
            <div className="text-center py-8">
              <CheckCircle className="w-16 h-16 text-gray-400 mx-auto mb-4" />
              <p className="text-gray-600">
                {searchValidated ? 'Nenhuma cota encontrada com esse critério.' : 'Nenhuma cota validada ainda.'}
              </p>
            </div>
          </Card>
        ) : (
          <div className="space-y-4">
            {filteredValidated.map((item, index) => (
              <Card key={item.id}>
                <div className="grid grid-cols-12 gap-4 items-center">
                  {/* Sequência */}
                  <div className="col-span-1">
                    <div className="w-10 h-10 rounded-full bg-green-100 text-green-800 font-bold flex items-center justify-center">
                      #{index + 1}
                    </div>
                  </div>

                  {/* Data/Hora */}
                  <div className="col-span-2">
                    <p className="text-xs text-gray-500">Data/Hora</p>
                    <p className="text-sm font-medium text-gray-900">
                      {formatDate(item.created_at)}
                    </p>
                  </div>

                  {/* Usuário */}
                  <div className="col-span-3">
                    <p className="text-xs text-gray-500">Usuário</p>
                    <p className="text-sm font-semibold text-gray-900">
                      {item.user_nickname}
                    </p>
                    <p className="text-xs text-gray-600">{item.user_email}</p>
                  </div>

                  {/* Números */}
                  <div className="col-span-6">
                    <p className="text-xs text-gray-500 mb-1">20 Dezenas</p>
                    {item.quota.numbers && item.quota.numbers.length === 20 ? (
                      <p className="text-xs text-gray-700">
                        {item.quota.numbers.sort((a, b) => a - b).join(', ')}
                      </p>
                    ) : (
                      <p className="text-xs text-orange-600">
                        ⚠️ Números ainda não escolhidos
                      </p>
                    )}
                  </div>
                </div>
              </Card>
            ))}
          </div>
        )}
      </div>
    </Layout>
  );
};

export default AdminDashboard;
