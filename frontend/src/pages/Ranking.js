import React, { useState, useEffect } from 'react';
import Layout from '../components/Layout';
import Card from '../components/Card';
import LoadingSpinner from '../components/LoadingSpinner';
import { cyclesAPI, rankingAPI } from '../services/api';
import { Trophy, Medal, Search, ChevronDown, ChevronUp } from 'lucide-react';

const Ranking = () => {
  const [loading, setLoading] = useState(true);
  const [transparencyData, setTransparencyData] = useState([]);
  const [searchTerm, setSearchTerm] = useState('');
  const [expandedQuota, setExpandedQuota] = useState(null);
  const [cycleData, setCycleData] = useState(null);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const cycleResponse = await cyclesAPI.getActive();
      const cycle = cycleResponse.data;
      setCycleData(cycle);

      const transparencyResponse = await rankingAPI.getTransparency(cycle.id);
      setTransparencyData(transparencyResponse.data.transparency);
    } catch (error) {
      console.error('Erro ao carregar ranking:', error);
    } finally {
      setLoading(false);
    }
  };

  const filteredData = transparencyData.filter(
    (item) =>
      item.nickname.toLowerCase().includes(searchTerm.toLowerCase())
  );

  const toggleExpand = (quotaId) => {
    setExpandedQuota(expandedQuota === quotaId ? null : quotaId);
  };

  const getPositionBadge = (position) => {
    if (position === 1) {
      return (
        <div className="flex items-center space-x-1 text-yellow-600">
          <Trophy className="w-6 h-6" />
          <span className="font-bold text-xl">1º</span>
        </div>
      );
    }
    if (position === 2) {
      return (
        <div className="flex items-center space-x-1 text-gray-500">
          <Medal className="w-6 h-6" />
          <span className="font-bold text-xl">2º</span>
        </div>
      );
    }
    if (position === 3) {
      return (
        <div className="flex items-center space-x-1 text-orange-600">
          <Medal className="w-6 h-6" />
          <span className="font-bold text-xl">3º</span>
        </div>
      );
    }
    return <span className="font-bold text-lg text-gray-600">{position}º</span>;
  };

  if (loading) {
    return (
      <Layout>
        <LoadingSpinner text="Carregando ranking..." />
      </Layout>
    );
  }

  return (
    <Layout>
      <div className="space-y-6">
        <div className="bg-white rounded-lg shadow-md p-6">
          <h1 className="text-2xl font-bold text-gray-900 mb-2">🏆 Ranking Geral</h1>
          <p className="text-gray-600 mb-4">
            {cycleData ? `Ciclo #${cycleData.cycle_number} - Transparência Total` : ''}
          </p>

          {/* Campo de Busca */}
          <div className="relative">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
            <input
              type="text"
              placeholder="Buscar por apelido..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="w-full pl-10 pr-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
          </div>
        </div>

        {filteredData.length === 0 ? (
          <Card>
            <p className="text-center text-gray-600 py-8">
              {searchTerm ? 'Nenhum resultado encontrado.' : 'Nenhuma cota cadastrada ainda.'}
            </p>
          </Card>
        ) : (
          <div className="space-y-4">
            {filteredData.map((item) => {
              const isExpanded = expandedQuota === item.quota_id;
              const isTopThree = item.position <= 3;

              return (
                <Card
                  key={item.quota_id}
                  className={`transition-all ${
                    isTopThree ? 'border-2 border-yellow-400 bg-gradient-to-r from-yellow-50 to-orange-50' : ''
                  }`}
                >
                  <div
                    className="flex items-center justify-between cursor-pointer"
                    onClick={() => toggleExpand(item.quota_id)}
                  >
                    <div className="flex items-center space-x-4 flex-1">
                      {getPositionBadge(item.position)}
                      
                      <div className="flex-1">
                        <h3 className="font-bold text-lg text-gray-900">{item.nickname}</h3>
                        <div className="flex items-center space-x-4 mt-1">
                          <span className="inline-flex items-center px-3 py-1 rounded-full bg-blue-100 text-blue-800 text-sm font-semibold">
                            {item.total_points} pontos
                          </span>
                          <span className="inline-flex items-center px-3 py-1 rounded-full bg-green-100 text-green-800 text-sm font-semibold">
                            {item.unique_hits} acertos únicos
                          </span>
                        </div>
                      </div>
                    </div>

                    {isExpanded ? (
                      <ChevronUp className="w-6 h-6 text-gray-400" />
                    ) : (
                      <ChevronDown className="w-6 h-6 text-gray-400" />
                    )}
                  </div>

                  {/* Grid de Números Expandido */}
                  {isExpanded && (
                    <div className="mt-6 pt-6 border-t border-gray-200">
                      <h4 className="font-semibold text-gray-900 mb-4">20 Números Escolhidos:</h4>
                      <div className="grid grid-cols-10 gap-2">
                        {item.numbers_status.map((numStatus) => (
                          <div
                            key={numStatus.number}
                            className={`aspect-square rounded-lg font-semibold text-sm flex items-center justify-center ${
                              numStatus.hit
                                ? 'bg-green-500 text-white shadow-lg'
                                : 'bg-gray-300 text-gray-600'
                            }`}
                            title={numStatus.hit ? 'Acertou!' : 'Não acertou'}
                          >
                            {numStatus.number}
                          </div>
                        ))}
                      </div>
                      <div className="mt-4 flex items-center space-x-4 text-sm">
                        <div className="flex items-center space-x-2">
                          <div className="w-4 h-4 rounded bg-green-500"></div>
                          <span className="text-gray-600">Acertou</span>
                        </div>
                        <div className="flex items-center space-x-2">
                          <div className="w-4 h-4 rounded bg-gray-300"></div>
                          <span className="text-gray-600">Não acertou</span>
                        </div>
                      </div>
                    </div>
                  )}
                </Card>
              );
            })}
          </div>
        )}
      </div>
    </Layout>
  );
};

export default Ranking;