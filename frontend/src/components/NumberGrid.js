import React from 'react';

const NumberGrid = ({ selectedNumbers, onToggle, maxSelection = 20, disabled = false }) => {
  const numbers = Array.from({ length: 80 }, (_, i) => i + 1);

  const handleClick = (number) => {
    if (disabled) return;
    
    if (selectedNumbers.includes(number)) {
      onToggle(selectedNumbers.filter(n => n !== number));
    } else {
      if (selectedNumbers.length < maxSelection) {
        onToggle([...selectedNumbers, number]);
      }
    }
  };

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <p className="text-sm text-gray-600">
          Selecione {maxSelection} números (1-80)
        </p>
        <div className="text-lg font-bold">
          <span className={selectedNumbers.length === maxSelection ? 'text-green-600' : 'text-blue-600'}>
            {selectedNumbers.length}
          </span>
          <span className="text-gray-400">/{maxSelection}</span>
        </div>
      </div>

      <div className="grid grid-cols-8 sm:grid-cols-10 gap-2">
        {numbers.map((number) => {
          const isSelected = selectedNumbers.includes(number);
          return (
            <button
              key={number}
              onClick={() => handleClick(number)}
              disabled={disabled}
              className={`
                aspect-square rounded-lg font-semibold text-sm transition-all
                ${
                  isSelected
                    ? 'bg-blue-600 text-white shadow-lg scale-105'
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200 hover:scale-105'
                }
                ${disabled ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'}
              `}
            >
              {number}
            </button>
          );
        })}
      </div>

      {selectedNumbers.length === maxSelection && (
        <div className="bg-green-50 border border-green-200 rounded-lg p-3">
          <p className="text-sm text-green-800 text-center font-medium">
            ✅ Seleção completa! {maxSelection} números escolhidos.
          </p>
        </div>
      )}
    </div>
  );
};

export default NumberGrid;