import React from "react";
// Компонент модального вікна для відображення повідомлення про помилку
export function ErrorModal({ message, onClose }) {
  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black opacity-90">
      <div className="bg-white max-w-8/12 rounded-2xl shadow-lg p-6 w-full text-center sm:max-w-4xl">
        <h2 className="text-xl font-bold text-red-600 mb-4 sm:text-2xl">Помилка</h2>
        <pre className="text-base font-semibold break-words whitespace-pre-wrap">
          {message}
        </pre>
        <button
          onClick={onClose}
          className="mt-6 bg-blue-600 text-white px-10 py-2 rounded shadow font-semibold hover:bg-[#FF9233] hover:text-white transition duration-300 ease-in-out"
        >
          Закрити
        </button>
      </div>
    </div>
  );
}
