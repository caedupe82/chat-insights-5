import React from 'react';
import Layout from '../components/Layout';
import Card from '../components/Card';
import { FileText } from 'lucide-react';

const Termos = () => {
  return (
    <Layout>
      <div className="max-w-4xl mx-auto space-y-6">
        <div className="bg-white rounded-lg shadow-md p-6">
          <div className="flex items-center space-x-3 mb-2">
            <FileText className="w-8 h-8 text-blue-600" />
            <h1 className="text-2xl font-bold text-gray-900">📜 Termos de Uso</h1>
          </div>
          <p className="text-gray-600">Regulamento do BolãoClub</p>
        </div>

        <Card>
          <div className="prose prose-blue max-w-none">
            <h2 className="text-xl font-bold text-gray-900 mb-4">1. Objeto da Aplicação</h2>
            <p className="text-gray-700 mb-4">
              O BolãoClub tem como objetivo automatizar integralmente a gestão de um bolão entre amigos baseado em ciclos de 20 concursos consecutivos da Quina, incluindo a organização de cotas, dezenas, pagamentos, validação de resultados, cálculo e distribuição de prêmios.
            </p>

            <h2 className="text-xl font-bold text-gray-900 mb-4 mt-6">2. Aquisição de Cotas</h2>
            <ul className="list-disc list-inside text-gray-700 space-y-2 mb-4">
              <li>Cada cota corresponde a 20 dezenas que participam dos 20 sorteios do ciclo.</li>
              <li>O preço unitário pode ser ajustado e será exibido antes da compra.</li>
              <li>A participação é confirmada apenas após pagamento validado.</li>
            </ul>

            <h2 className="text-xl font-bold text-gray-900 mb-4 mt-6">3. Sistema de Pagamento</h2>
            <ul className="list-disc list-inside text-gray-700 space-y-2 mb-4">
              <li><strong>Forma aceita:</strong> Apenas PIX</li>
              <li><strong>Validação automática:</strong> Titularidade, valor exato, horário da operação, código de autenticação</li>
              <li>Cotas não pagas dentro do prazo são automaticamente canceladas</li>
            </ul>

            <h2 className="text-xl font-bold text-gray-900 mb-4 mt-6">4. Escolha e Validação de Dezenas</h2>
            <ul className="list-disc list-inside text-gray-700 space-y-2 mb-4">
              <li>Cada participante deve escolher 20 números (1-80)</li>
              <li>O aplicativo verifica automaticamente: quantidade correta, repetições, números fora da faixa</li>
              <li>Todas as correções feitas são registradas e exibidas</li>
            </ul>

            <h2 className="text-xl font-bold text-gray-900 mb-4 mt-6">5. Taxa de Administração e Premiação</h2>
            <p className="text-gray-700 mb-2">
              <strong>Taxa de administração:</strong> 15% do total arrecadado
            </p>
            <p className="text-gray-700 mb-4">
              <strong>Montante Líquido de Premiação (MLP):</strong> 85% do total arrecadado
            </p>

            <h3 className="text-lg font-semibold text-gray-900 mb-3 mt-4">Distribuição dos Prêmios:</h3>
            <ul className="list-disc list-inside text-gray-700 space-y-2 mb-4">
              <li><strong>Prêmio Principal (35%):</strong> Maior pontuação ao final dos 20 sorteios</li>
              <li><strong>2º Colocado (8%):</strong> Segunda maior pontuação</li>
              <li><strong>Pé Frio (2%):</strong> Menor pontuação</li>
              <li><strong>Acumulado 20 Pontos (20%):</strong> Primeiro a atingir 20 pontos</li>
              <li><strong>10 Pontos (10%):</strong> Primeiro a atingir 10 pontos</li>
              <li><strong>Décimo Terceiro (10%):</strong> Quina entre 7º e 19º sorteio</li>
              <li><strong>Quina 1º Sorteio (10%):</strong> Quina no primeiro sorteio</li>
            </ul>

            <h2 className="text-xl font-bold text-gray-900 mb-4 mt-6">6. Transparência</h2>
            <p className="text-gray-700 mb-4">
              O aplicativo exibe todas as cotas, dezenas, rankings, relatórios e auditorias. Todos os participantes podem ver os apelidos e números escolhidos de cada um, garantindo transparência total.
            </p>

            <h2 className="text-xl font-bold text-gray-900 mb-4 mt-6">7. Privacidade</h2>
            <p className="text-gray-700 mb-4">
              Proteção total conforme LGPD. O nome completo é visível apenas para o administrador. No ranking e relatórios, apenas o apelido é exibido.
            </p>

            <h2 className="text-xl font-bold text-gray-900 mb-4 mt-6">8. Uso Adequado</h2>
            <p className="text-gray-700 mb-4">
              São proibidas fraudes, múltiplas contas enganosas e tentativas de manipulação de resultados.
            </p>

            <h2 className="text-xl font-bold text-gray-900 mb-4 mt-6">9. Auditoria</h2>
            <p className="text-gray-700 mb-4">
              Logs imutáveis com hash SHA-256 público para autenticação. Todas as ações críticas são registradas e verificáveis.
            </p>

            <h2 className="text-xl font-bold text-gray-900 mb-4 mt-6">10. Suporte</h2>
            <p className="text-gray-700 mb-4">
              Disponível via chat interno, e-mail e FAQ, com prazo de resposta de 24-48h úteis.
            </p>

            <div className="bg-blue-50 border border-blue-200 rounded-lg p-6 mt-8">
              <p className="text-sm text-blue-800">
                <strong>Acordo:</strong> O uso deste aplicativo implica plena concordância com este regulamento.
              </p>
            </div>
          </div>
        </Card>
      </div>
    </Layout>
  );
};

export default Termos;