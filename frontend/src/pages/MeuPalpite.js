import React, { useState, useEffect } from 'react';
import Layout from '../components/Layout';
import Card from '../components/Card';
import LoadingSpinner from '../components/LoadingSpinner';
import NumberGrid from '../components/NumberGrid';
import { cyclesAPI, quotasAPI, paymentsAPI } from '../services/api';
import { useAuth } from '../context/AuthContext';
import { ShoppingCart, Ticket, Save, RotateCcw, Trash2, Upload, CheckCircle, Clock, XCircle } from 'lucide-react';

const MeuPalpite = () => {
  const { user } = useAuth();
  const [loading, setLoading] = useState(true);
  const [creatingQuota, setCreatingQuota] = useState(false);
  const [cycleData, setCycleData] = useState(null);
  const [myQuotas, setMyQuotas] = useState([]);
  const [selectedQuota, setSelectedQuota] = useState(null);
  const [selectedNumbers, setSelectedNumbers] = useState([]);
  const [showGrid, setShowGrid] = useState(false);
  const [showUploadModal, setShowUploadModal] = useState(false);
  const [uploadData, setUploadData] = useState({ payerName: '', file: null });

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const cycleResponse = await cyclesAPI.getActive();
      const cycle = cycleResponse.data;
      setCycleData(cycle);

      const quotasResponse = await quotasAPI.getMyByCycle(cycle.id);
      // Filtra cotas canceladas
      const activeQuotas = quotasResponse.data.filter(q => q.payment_status !== 'cancelled' && q.is_active);
      
      // Busca informações de pagamento para cada cota
      const quotasWithPayments = await Promise.all(
        activeQuotas.map(async (quota) => {
          try {
            const paymentsResponse = await paymentsAPI.getMy();
            const payment = paymentsResponse.data.find(p => p.quota_id === quota.id);
            return { ...quota, payment };
          } catch {
            return quota;
          }
        })
      );
      
      setMyQuotas(quotasWithPayments);
    } catch (error) {
      console.error('Erro ao carregar dados:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleComprarCota = async () => {
    if (!cycleData || !user || creatingQuota) return;

    try {
      setCreatingQuota(true);
      console.log('Criando cota para usuário:', user.id, 'ciclo:', cycleData.id);
      await quotasAPI.create(cycleData.id, user.id);
      alert('✅ Cota criada com sucesso! Agora faça o upload do comprovante PIX.');
      await fetchData();
    } catch (error) {
      console.error('Erro ao criar cota:', error);
      alert('❌ Erro ao criar cota: ' + (error.response?.data?.detail || error.message));
    } finally {
      setCreatingQuota(false);
    }
  };

  const handleSelectQuota = (quota) => {
    setSelectedQuota(quota);
    setSelectedNumbers(quota.numbers || []);
    // Se a cota já tem números salvos, não mostra a grid automaticamente
    setShowGrid(!(quota.numbers && quota.numbers.length === 20));
  };

  const handleSaveNumbers = async () => {
    if (!selectedQuota) return;

    if (selectedNumbers.length !== 20) {
      alert('⚠️ Você precisa selecionar exatamente 20 números!');
      return;
    }

    try {
      setLoading(true);
      await quotasAPI.updateNumbers(selectedQuota.id, selectedNumbers);
      alert('✅ Números salvos com sucesso!');
      setShowGrid(false); // Esconde a grid após salvar
      await fetchData();
    } catch (error) {
      alert('❌ Erro ao salvar números: ' + (error.response?.data?.detail || error.message));
    } finally {
      setLoading(false);
    }
  };

  const handleClearSelection = () => {
    setSelectedNumbers([]);
  };

  const handleDeleteQuota = async (quotaId) => {
    if (!window.confirm('Tem certeza que deseja excluir esta cota?')) return;

    try {
      setLoading(true);
      await quotasAPI.delete(quotaId);
      alert('✅ Cota excluída com sucesso!');
      await fetchData();
      if (selectedQuota?.id === quotaId) {
        setSelectedQuota(null);
        setSelectedNumbers([]);
      }
    } catch (error) {
      alert('❌ Erro ao excluir cota: ' + (error.response?.data?.detail || error.message));
    } finally {
      setLoading(false);
    }
  };

  const handleUploadPayment = async (quotaId) => {
    setSelectedQuota(myQuotas.find(q => q.id === quotaId));
    setShowUploadModal(true);
  };

  const handleSubmitPayment = async () => {
    if (!uploadData.payerName || !uploadData.file) {
      alert('⚠️ Preencha todos os campos!');
      return;
    }

    try {
      setLoading(true);
      await paymentsAPI.upload(selectedQuota.id, uploadData.payerName, uploadData.file);
      alert('✅ Comprovante enviado! Aguarde a validação do administrador.');
      setShowUploadModal(false);
      setUploadData({ payerName: '', file: null });
      await fetchData();
    } catch (error) {
      alert('❌ Erro ao enviar comprovante: ' + (error.response?.data?.detail || error.message));
    } finally {
      setLoading(false);
    }
  };

  const getStatusBadge = (status) => {
    const statusConfig = {
      paid: { icon: CheckCircle, text: 'COTA VALIDADA', color: 'bg-green-100 text-green-800 border-green-200' },
      pending: { icon: Clock, text: 'COTA NÃO VALIDADA', color: 'bg-yellow-100 text-yellow-800 border-yellow-200' },
      rejected: { icon: XCircle, text: 'COTA REJEITADA', color: 'bg-red-100 text-red-800 border-red-200' },
      cancelled: { icon: XCircle, text: 'COTA CANCELADA', color: 'bg-gray-100 text-gray-800 border-gray-200' },
    };

    const config = statusConfig[status] || statusConfig.pending;
    const Icon = config.icon;

    return (
      <span className={`inline-flex items-center space-x-1 px-3 py-1 rounded-full border text-xs font-semibold ${config.color}`}>
        <Icon className="w-4 h-4" />
        <span>{config.text}</span>
      </span>
    );
  };

  if (loading && !cycleData) {
    return (
      <Layout>
        <LoadingSpinner text="Carregando..." />
      </Layout>
    );
  }

  return (
    <Layout>
      <div className="space-y-6">
        {/* Botão Comprar Cota */}
        <Card>
          <button
            onClick={handleComprarCota}
            disabled={creatingQuota || loading}
            className="w-full bg-blue-600 text-white py-4 rounded-lg font-semibold text-lg hover:bg-blue-700 transition-colors flex items-center justify-center space-x-2 disabled:bg-blue-400 disabled:cursor-not-allowed"
          >
            {creatingQuota ? (
              <>
                <div className="animate-spin rounded-full h-6 w-6 border-2 border-white border-t-transparent"></div>
                <span>Criando cota...</span>
              </>
            ) : (
              <>
                <ShoppingCart className="w-6 h-6" />
                <span>🛒 Comprar Nova Cota</span>
              </>
            )}
          </button>
        </Card>

        {/* Minhas Cotas */}
        <Card title="🎫 Minhas Cotas">
          {myQuotas.length === 0 ? (
            <p className="text-center text-gray-600 py-4">Você ainda não possui cotas neste ciclo.</p>
          ) : (
            <div className="space-y-4">
              {myQuotas.map((quota, index) => (
                <div
                  key={quota.id}
                  className={`border-2 rounded-lg p-4 cursor-pointer transition-all ${
                    selectedQuota?.id === quota.id
                      ? 'border-blue-600 bg-blue-50'
                      : 'border-gray-200 hover:border-blue-300'
                  }`}
                  onClick={() => handleSelectQuota(quota)}
                >
                  <div className="flex justify-between items-start mb-3">
                    <div className="flex-1">
                      <h3 className="font-semibold text-gray-900 flex items-center space-x-2">
                        <Ticket className="w-5 h-5" />
                        <span>Cota #{index + 1}</span>
                      </h3>
                      <p className="text-sm text-gray-500 mt-1">
                        {quota.numbers && quota.numbers.length === 20
                          ? '20 números escolhidos'
                          : 'Escolha seus 20 números'}
                      </p>
                      
                      {/* Motivo de recusa */}
                      {quota.payment_status === 'rejected' && quota.payment?.admin_notes && (
                        <div className="mt-2 p-2 bg-red-50 border border-red-200 rounded">
                          <p className="text-xs font-semibold text-red-800">❌ Motivo da Recusa:</p>
                          <p className="text-xs text-red-700 mt-1">{quota.payment.admin_notes}</p>
                        </div>
                      )}
                      
                      {/* Mostrar números salvos */}
                      {quota.numbers && quota.numbers.length === 20 && (
                        <div className="mt-3 pt-3 border-t border-gray-200">
                          <p className="text-xs text-gray-600 mb-2">
                            <span className="font-semibold">Números:</span> {quota.numbers.sort((a, b) => a - b).join(', ')}
                          </p>
                          {quota.numbers_saved_at && (
                            <p className="text-xs text-gray-500">
                              ✅ Salvo em: {new Date(quota.numbers_saved_at).toLocaleString('pt-BR')}
                            </p>
                          )}
                          {quota.numbers_altered_at && (
                            <p className="text-xs text-orange-600">
                              🔄 Alterado em: {new Date(quota.numbers_altered_at).toLocaleString('pt-BR')}
                            </p>
                          )}
                        </div>
                      )}
                    </div>
                    {getStatusBadge(quota.payment_status)}
                  </div>

                  <div className="flex space-x-2">
                    {quota.payment_status === 'pending' && (
                      <button
                        onClick={(e) => {
                          e.stopPropagation();
                          handleUploadPayment(quota.id);
                        }}
                        className="flex-1 bg-green-600 text-white px-4 py-2 rounded-lg text-sm font-medium hover:bg-green-700 transition-colors flex items-center justify-center space-x-1"
                      >
                        <Upload className="w-4 h-4" />
                        <span>Enviar Comprovante</span>
                      </button>
                    )}
                    {quota.payment_status !== 'paid' && (
                      <button
                        onClick={(e) => {
                          e.stopPropagation();
                          handleDeleteQuota(quota.id);
                        }}
                        className="bg-red-600 text-white px-4 py-2 rounded-lg text-sm font-medium hover:bg-red-700 transition-colors flex items-center space-x-1"
                      >
                        <Trash2 className="w-4 h-4" />
                        <span>Excluir</span>
                      </button>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </Card>

        {/* Grid de Números */}
        {selectedQuota && (
          <Card>
            {selectedQuota.payment_status !== 'paid' ? (
              <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
                <p className="text-sm text-yellow-800">
                  ⚠️ Esta cota ainda não foi validada. Complete o pagamento para poder escolher os números.
                </p>
              </div>
            ) : (
              <>
                {/* Se não está mostrando a grid E já tem números salvos, mostra botão para alterar */}
                {!showGrid && selectedQuota.numbers && selectedQuota.numbers.length === 20 ? (
                  <div className="text-center py-6">
                    <p className="text-gray-600 mb-4">
                      ✅ Seus números foram salvos com sucesso!
                    </p>
                    <button
                      onClick={() => setShowGrid(true)}
                      className="bg-blue-600 text-white px-6 py-2 rounded-lg font-medium hover:bg-blue-700 transition-colors"
                    >
                      Alterar Dezenas
                    </button>
                  </div>
                ) : (
                  <>
                    <h3 className="text-lg font-semibold text-gray-900 mb-4">
                      Escolha seus 20 números (1-80)
                    </h3>

                    <NumberGrid
                      selectedNumbers={selectedNumbers}
                      onToggle={setSelectedNumbers}
                      maxSelection={20}
                      disabled={false}
                    />

                    <div className="flex space-x-4 mt-6">
                      <button
                        onClick={handleSaveNumbers}
                        disabled={selectedNumbers.length !== 20}
                        className="flex-1 bg-blue-600 text-white py-3 rounded-lg font-semibold hover:bg-blue-700 transition-colors disabled:bg-gray-400 disabled:cursor-not-allowed flex items-center justify-center space-x-2"
                      >
                        <Save className="w-5 h-5" />
                        <span>Salvar Números</span>
                      </button>
                      <button
                        onClick={handleClearSelection}
                        className="bg-gray-600 text-white px-6 py-3 rounded-lg font-semibold hover:bg-gray-700 transition-colors flex items-center space-x-2"
                      >
                        <RotateCcw className="w-5 h-5" />
                        <span>Limpar</span>
                      </button>
                    </div>
                  </>
                )}
              </>
            )}
          </Card>
        )}
      </div>

      {/* Modal de Upload de Comprovante */}
      {showUploadModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-2xl p-6 max-w-md w-full">
            <h3 className="text-xl font-bold text-gray-900 mb-4">📤 Enviar Comprovante PIX</h3>
            
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Nome do Pagador
                </label>
                <input
                  type="text"
                  value={uploadData.payerName}
                  onChange={(e) => setUploadData({ ...uploadData, payerName: e.target.value })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  placeholder="Seu nome completo"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Comprovante (imagem ou PDF)
                </label>
                <input
                  type="file"
                  accept="image/*,.pdf"
                  onChange={(e) => setUploadData({ ...uploadData, file: e.target.files[0] })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>

              <div className="bg-blue-50 border border-blue-200 rounded-lg p-3">
                <p className="text-sm text-blue-800">
                  ℹ️ O comprovante será validado pelo administrador. Você será notificado quando a cota for aprovada.
                </p>
              </div>
            </div>

            <div className="flex space-x-3 mt-6">
              <button
                onClick={handleSubmitPayment}
                className="flex-1 bg-blue-600 text-white py-3 rounded-lg font-semibold hover:bg-blue-700 transition-colors"
              >
                Enviar
              </button>
              <button
                onClick={() => setShowUploadModal(false)}
                className="bg-gray-300 text-gray-700 px-6 py-3 rounded-lg font-semibold hover:bg-gray-400 transition-colors"
              >
                Cancelar
              </button>
            </div>
          </div>
        </div>
      )}
    </Layout>
  );
};

export default MeuPalpite;
