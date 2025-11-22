import React, { useState, useEffect } from 'react';
import Layout from '../components/Layout';
import Card from '../components/Card';
import LoadingSpinner from '../components/LoadingSpinner';
import { cyclesAPI, drawsAPI } from '../services/api';
import { Calendar, CheckCircle } from 'lucide-react';

const Resultados = () => {
  const [loading, setLoading] = useState(true);
  const [draws, setDraws] = useState([]);
  const [cycleData, setCycleData] = useState(null);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const cycleResponse = await cyclesAPI.getActive();
      const cycle = cycleResponse.data;
      setCycleData(cycle);

      const drawsResponse = await drawsAPI.getByCycle(cycle.id);
      setDraws(drawsResponse.data);
    } catch (error) {
      console.error('Erro ao carregar resultados:', error);
    } finally {
      setLoading(false);
    }
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('pt-BR', {
      day: '2-digit',
      month: '2-digit',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  if (loading) {
    return (
      <Layout>
        <LoadingSpinner text="Carregando resultados..." />
      </Layout>
    );
  }

  return (
    <Layout>
      <div className="space-y-6">
        <div className="bg-white rounded-lg shadow-md p-6">
          <h1 className="text-2xl font-bold text-gray-900 mb-2">📈 Resultados dos Sorteios
          </h1>
          <p className="text-gray-600">
            {cycleData ? `Ciclo #${cycleData.cycle_number} - ${cycleData.month_reference}` : ''}
          </p>
        </div>

        {draws.length === 0 ? (
          <Card>
            <p className="text-center text-gray-600 py-8">
              Nenhum sorteio realizado ainda neste ciclo.
            </p>
          </Card>
        ) : (
          <div className="grid gap-4">
            {draws.map((draw) => (
              <Card key={draw.id}>
                <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
                  <div className="flex-1">
                    <div className="flex items-center space-x-2 mb-2">
                      <span className="inline-flex items-center px-3 py-1 rounded-full bg-blue-100 text-blue-800 text-sm font-semibold">
                        {draw.draw_number}º Sorteio
                      </span>
                      {draw.is_processed && (
                        <span className="inline-flex items-center space-x-1 px-3 py-1 rounded-full bg-green-100 text-green-800 text-xs font-semibold">
                          <CheckCircle className="w-3 h-3" />
                          <span>Processado</span>
                        </span>
                      )}
                    </div>
                    <div className="flex items-center space-x-2 text-sm text-gray-600">
                      <Calendar className="w-4 h-4" />
                      <span>Concurso {draw.contest_number}</span>
                      <span>•</span>
                      <span>{formatDate(draw.draw_date)}</span>
                    </div>
                  </div>

                  {/* Bolas com números sorteados */}
                  <div className="flex flex-wrap gap-2">
                    {draw.winning_numbers.map((number) => (
                      <div
                        key={number}
                        className="w-12 h-12 rounded-full bg-gradient-to-br from-blue-500 to-blue-700 flex items-center justify-center shadow-lg"
                      >
                        <span className="text-white font-bold text-lg">{number}</span>
                      </div>
                    ))}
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

export default Resultados;