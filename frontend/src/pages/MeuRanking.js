import React, { useState, useEffect } from 'react';
import Layout from '../components/Layout';
import Card from '../components/Card';
import LoadingSpinner from '../components/LoadingSpinner';
import { rankingAPI } from '../services/api';
import { Trophy, TrendingUp } from 'lucide-react';

const MeuRanking = () => {
  const [loading, setLoading] = useState(true);
  const [myQuotas, setMyQuotas] = useState([]);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const response = await rankingAPI.getMy();
      setMyQuotas(response.data.my_quotas);
    } catch (error) {
      console.error('Erro ao carregar meu ranking:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <Layout>
        <LoadingSpinner text="Carregando seu ranking..." />
      </Layout>
    );
  }

  return (
    <Layout>
      <div className="space-y-6">
        <div className="bg-white rounded-lg shadow-md p-6">
          <h1 className="text-2xl font-bold text-gray-900 mb-2">👤 Meu Ranking</h1>
          <p className="text-gray-600">Histórico de todas as suas cotas</p>
        </div>

        {myQuotas.length === 0 ? (
          <Card>
            <p className="text-center text-gray-600 py-8">
              Você ainda não possui cotas cadastradas.
            </p>
          </Card>
        ) : (
          <div className="space-y-4">
            {myQuotas.map((quota, index) => (
              <Card key={quota.quota_id}>
                <div className="flex items-center justify-between mb-4">
                  <div>
                    <h3 className="font-bold text-lg text-gray-900">
                      Ciclo #{quota.cycle_number}
                    </h3>
                    <p className="text-sm text-gray-600">{quota.month_reference}</p>
                  </div>
                  <div className="text-right">
                    <div className="flex items-center space-x-2">
                      <TrendingUp className="w-5 h-5 text-blue-600" />
                      <span className="text-2xl font-bold text-blue-600">
                        {quota.total_points}
                      </span>
                      <span className="text-gray-600">pts</span>
                    </div>
                    <p className="text-sm text-gray-600 mt-1">
                      {quota.unique_hits} acertos únicos
                    </p>
                  </div>
                </div>

                {quota.numbers && quota.numbers.length > 0 && (
                  <div>
                    <h4 className="font-semibold text-gray-900 mb-3">20 Números:</h4>
                    <div className="grid grid-cols-10 gap-2">
                      {quota.numbers.map((number) => (
                        <div
                          key={number}
                          className="aspect-square rounded-lg bg-blue-100 text-blue-800 font-semibold text-sm flex items-center justify-center"
                        >
                          {number}
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                <div className="mt-4 pt-4 border-t border-gray-200">
                  <span
                    className={`inline-flex px-3 py-1 rounded-full text-sm font-semibold ${
                      quota.payment_status === 'paid'
                        ? 'bg-green-100 text-green-800'
                        : 'bg-yellow-100 text-yellow-800'
                    }`}
                  >
                    {quota.payment_status === 'paid' ? '✅ Validada' : '⏳ Pendente'}
                  </span>
                </div>
              </Card>
            ))}
          </div>
        )}
      </div>
    </Layout>
  );
};

export default MeuRanking;