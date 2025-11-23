import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import Layout from '../components/Layout';
import Card from '../components/Card';
import LoadingSpinner from '../components/LoadingSpinner';
import { cyclesAPI, quotasAPI, prizesAPI } from '../services/api';
import { Calendar, TrendingUp, Trophy, CheckCircle, Clock, XCircle } from 'lucide-react';

const Home = () => {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [cycleData, setCycleData] = useState(null);
  const [myQuotas, setMyQuotas] = useState([]);
  const [prizesInfo, setPrizesInfo] = useState(null);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      console.log('🔄 Iniciando carregamento da página inicial...');
      
      // Busca ciclo ativo
      console.log('📅 Buscando ciclo ativo...');
      const cycleResponse = await cyclesAPI.getActive();
      const cycle = cycleResponse.data;
      console.log('✅ Ciclo carregado:', cycle);
      setCycleData(cycle);

      // Busca minhas cotas deste ciclo
      console.log('🎫 Buscando minhas cotas...');
      const quotasResponse = await quotasAPI.getMyByCycle(cycle.id);
      console.log('✅ Cotas carregadas:', quotasResponse.data);
      // Filtra cotas canceladas
      const activeQuotas = quotasResponse.data.filter(q => q.payment_status !== 'cancelled' && q.is_active);
      
      // Busca informações de pagamento para cada cota (para pegar motivo de recusa)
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

      // Busca informações dos prêmios
      console.log('🏆 Buscando informações dos prêmios...');
      const prizesResponse = await prizesAPI.getInfo(cycle.id);
      console.log('✅ Prêmios carregados:', prizesResponse.data);
      setPrizesInfo(prizesResponse.data);

      console.log('✅ Página inicial carregada com sucesso!');
    } catch (error) {
      console.error('❌ Erro ao carregar dados da página inicial:', error);
      console.error('Detalhes do erro:', error.response?.data || error.message);
      setError('Erro ao carregar dados. Por favor, tente novamente.');
    } finally {
      console.log('🏁 Finalizando carregamento...');
      setLoading(false);
    }
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('pt-BR');
  };

  const formatCurrency = (value) => {
    return new Intl.NumberFormat('pt-BR', {
      style: 'currency',
      currency: 'BRL'
    }).format(value);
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

  if (loading) {
    console.log('🔄 Estado de loading: TRUE - mostrando spinner');
    return (
      <Layout>
        <LoadingSpinner text="Carregando informações do ciclo..." />
      </Layout>
    );
  }
  
  console.log('✅ Loading FALSE - renderizando página');
  console.log('📊 Dados:', { cycleData, myQuotas, prizesInfo, error });

  if (error) {
    return (
      <Layout>
        <Card>
          <div className="text-center py-8">
            <p className="text-red-600 font-semibold mb-4">{error}</p>
            <button
              onClick={() => window.location.reload()}
              className="bg-blue-600 text-white px-6 py-2 rounded-lg hover:bg-blue-700"
            >
              Recarregar Página
            </button>
          </div>
        </Card>
      </Layout>
    );
  }

  if (!cycleData) {
    console.log('⚠️ Nenhum ciclo ativo');
    return (
      <Layout>
        <Card>
          <p className="text-center text-gray-600">Nenhum ciclo ativo no momento.</p>
        </Card>
      </Layout>
    );
  }

  return (
    <Layout>
      <div className="space-y-6">
        {/* Primeira Linha: Ciclo + Datas Importantes */}
        <div className="grid md:grid-cols-2 gap-6">
          {/* BLOCO 1: Info do Ciclo */}
          <Card title={`📅 Ciclo #${cycleData.cycle_number}`}>
            <div className="space-y-3">
              <div className="flex justify-between items-center">
                <span className="text-gray-600">Mês de Referência:</span>
                <span className="font-semibold text-gray-900">{cycleData.month_reference}</span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-gray-600">ID do Ciclo:</span>
                <span className="font-mono text-sm text-gray-900">#{cycleData.cycle_number}</span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-gray-600">Valor da Cota:</span>
                <span className="text-xl font-bold text-green-600">
                  {formatCurrency(cycleData.quota_price)}
                </span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-gray-600">Status do Ciclo:</span>
                <span className="inline-flex px-3 py-1 rounded-full bg-green-100 text-green-800 text-sm font-semibold">
                  {cycleData.status === 'active' ? '🟢 Ativo' : cycleData.status}
                </span>
              </div>
            </div>
          </Card>

          {/* BLOCO 3: Datas Importantes */}
          <Card title="📅 Datas Importantes">
            <div className="space-y-3">
              <div className="flex items-start space-x-2">
                <Calendar className="w-5 h-5 text-blue-600 mt-0.5" />
                <div className="flex-1">
                  <p className="text-sm text-gray-600">Abertura do Sistema</p>
                  <p className="font-semibold text-gray-900">{formatDate(cycleData.start_date)}</p>
                </div>
              </div>
              <div className="flex items-start space-x-2">
                <Calendar className="w-5 h-5 text-orange-600 mt-0.5" />
                <div className="flex-1">
                  <p className="text-sm text-gray-600">Fechamento do Sistema</p>
                  <p className="font-semibold text-gray-900">{formatDate(cycleData.end_date)}</p>
                </div>
              </div>
              <div className="flex items-start space-x-2">
                <Calendar className="w-5 h-5 text-purple-600 mt-0.5" />
                <div className="flex-1">
                  <p className="text-sm text-gray-600">Limite para Escolher Dezenas</p>
                  <p className="font-semibold text-gray-900">{formatDate(cycleData.picks_deadline)}</p>
                </div>
              </div>
              <div className="flex items-start space-x-2">
                <Calendar className="w-5 h-5 text-red-600 mt-0.5" />
                <div className="flex-1">
                  <p className="text-sm text-gray-600">Limite para Alterar Dezenas</p>
                  <p className="font-semibold text-gray-900">{formatDate(cycleData.alter_deadline)}</p>
                </div>
              </div>
              <div className="flex items-start space-x-2">
                <Calendar className="w-5 h-5 text-green-600 mt-0.5" />
                <div className="flex-1">
                  <p className="text-sm text-gray-600">Data do Primeiro Sorteio</p>
                  <p className="font-semibold text-gray-900">{formatDate(cycleData.first_draw_date)}</p>
                </div>
              </div>
            </div>
          </Card>
        </div>

        {/* Segunda Linha: Minhas Cotas */}
        <Card title="🎫 Minhas Cotas">
          {myQuotas.length === 0 ? (
            <div className="text-center py-8">
              <p className="text-gray-600 mb-4">Você ainda não possui cotas neste ciclo.</p>
              <button
                onClick={() => navigate('/meu-palpite')}
                className="bg-blue-600 text-white px-6 py-3 rounded-lg font-semibold hover:bg-blue-700 transition-colors"
              >
                🛒 Comprar Cota
              </button>
            </div>
          ) : (
            <div className="space-y-4">
              {myQuotas.map((quota, index) => (
                <div key={quota.id} className="border border-gray-200 rounded-lg p-4 hover:border-blue-300 transition-colors">
                  <div className="flex justify-between items-center mb-2">
                    <h3 className="font-semibold text-gray-900">Cota #{index + 1}</h3>
                    {getStatusBadge(quota.payment_status)}
                  </div>
                  
                  {/* Motivo de recusa */}
                  {quota.payment_status === 'rejected' && quota.payment?.admin_notes && (
                    <div className="mb-3 p-3 bg-red-50 border border-red-200 rounded-lg">
                      <p className="text-xs font-semibold text-red-800 mb-1">❌ Motivo da Recusa:</p>
                      <p className="text-sm text-red-700">{quota.payment.admin_notes}</p>
                    </div>
                  )}
                  
                  <div className="flex justify-between items-center text-sm">
                    <span className="text-gray-600">Pontuação:</span>
                    <span className="text-xl font-bold text-blue-600">{quota.total_points} pts</span>
                  </div>
                  {quota.numbers && quota.numbers.length === 20 && (
                    <div className="mt-3 pt-3 border-t border-gray-100">
                      <p className="text-xs text-gray-600 mb-2">
                        <span className="font-semibold">Números escolhidos:</span> {quota.numbers.sort((a, b) => a - b).join(', ')}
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
              ))}
            </div>
          )}
        </Card>

        {/* Terceira Linha: Estatísticas */}
        <Card title="📊 Estatísticas do Ciclo">
          <div className="grid grid-cols-2 gap-6">
            <div className="text-center p-4 bg-blue-50 rounded-lg">
              <TrendingUp className="w-8 h-8 text-blue-600 mx-auto mb-2" />
              <p className="text-3xl font-bold text-blue-600">{cycleData.total_participants}</p>
              <p className="text-sm text-gray-600">Total de Participantes</p>
            </div>
            <div className="text-center p-4 bg-green-50 rounded-lg">
              <Trophy className="w-8 h-8 text-green-600 mx-auto mb-2" />
              <p className="text-3xl font-bold text-green-600">{cycleData.quotas_sold}</p>
              <p className="text-sm text-gray-600">Cotas Vendidas</p>
            </div>
          </div>
        </Card>

        {/* Quarta Linha: Valores dos Prêmios */}
        <Card title="🏆 Valores dos Prêmios">
          {prizesInfo && (
            <div className="space-y-3">
              <div className="bg-gradient-to-r from-yellow-50 to-orange-50 border border-yellow-200 rounded-lg p-4 mb-4">
                <div className="flex justify-between items-center">
                  <span className="text-lg font-semibold text-gray-900">💰 MLP Total (85%)</span>
                  <span className="text-2xl font-bold text-green-600">
                    {formatCurrency(prizesInfo.mlp_value)}
                  </span>
                </div>
                <p className="text-xs text-gray-600 mt-1">
                  Arrecadado: {formatCurrency(prizesInfo.total_collected)}
                </p>
              </div>

              {prizesInfo.prizes.map((prize) => (
                <div key={prize.prize_type} className="flex justify-between items-center py-2 border-b border-gray-100">
                  <div>
                    <p className="font-medium text-gray-900">{prize.name}</p>
                    <p className="text-xs text-gray-500">
                      {prize.percentage}% • {prize.winner_nickname}
                    </p>
                  </div>
                  <span className="text-lg font-bold text-green-600">
                    {formatCurrency(prize.amount)}
                  </span>
                </div>
              ))}
            </div>
          )}
        </Card>
      </div>
    </Layout>
  );
};

export default Home;
