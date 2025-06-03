import { useLocation, useNavigate } from "react-router-dom";

export default function ResultPage() {
  const location = useLocation();
  const navigate = useNavigate();
  const quizData = location.state?.quizData || [];
  const formUrl = location.state?.formUrl || "";
  const tests = quizData;

  const optionLetters = ['а)', 'б)', 'в)', 'г)'];
  
  const formattedHTML = tests.map((test, idx) => {
    const optionEntries = Object.entries(test.options);

    return (
      <div key={idx} className="mb-6">
        <p className="font-semibold mb-2">{`${idx + 1}. ${test.question}`}</p>
        <ul className="list-none pl-4">
          {optionEntries.map(([key, value], i) => {
            const isCorrect = key === String(test.correct_option);
            return (
              <li key={key} className={isCorrect ? "text-green-600 font-semibold" : ""}>
                {optionLetters[i]} {value}
              </li>
            );
          })}
        </ul>
      </div>
    );
  });

  const copyToClipboard = async () => {
    const textToCopy = tests.map((test, idx) => {
      const optionEntries = Object.entries(test.options).map(
        ([_, value], i) => `    ${optionLetters[i]} ${value}`
      );

      const correctIndex = Object.keys(test.options).findIndex(
        key => key === String(test.correct_option)
      );

      const correctLetter = optionLetters[correctIndex] || '';

      return `${idx + 1}. ${test.question}\n${optionEntries.join('\n')}\nПравильна відповідь: ${correctLetter}`;
    }).join('\n\n');

    await navigator.clipboard.writeText(textToCopy);
    alert("Скопійовано до буфера обміну!");
  };

  const downloadFile = async (type) => {
    const endpoint = type === "pdf" ? "/download-pdf" : "/download-docx";
    const response = await fetch(`http://localhost:10000/api${endpoint}`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ tests }),
    });

    if (!response.ok) {
      alert("Помилка при завантаженні файлу");
      return;
    }

    const blob = await response.blob();
    const url = window.URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.setAttribute("download", `Test.${type}`);
    document.body.appendChild(link);
    link.click();
    link.remove();
  };

  return (
    <div className="mt-2 p-8 max-w-4xl mx-auto">
      <h1 className="text-xl font-bold mb-4 sm:text-2xl">Результат генерації тестів</h1>
      <div className="bg-gray-100 p-4 rounded max-h-[500px] overflow-auto">
        {formattedHTML}
      </div>
      <div className="flex flex-wrap gap-4 mt-6">
        <button
          onClick={copyToClipboard}
          className="bg-blue-500 text-white px-4 py-2 rounded hover:bg-blue-700 transition duration-300 ease-in-out"
        >
          📋 Скопіювати
        </button>
        <button
          onClick={() => downloadFile("pdf")}
          className="bg-purple-600 text-white px-4 py-2 rounded hover:bg-purple-800 transition duration-300 ease-in-out"
        >
          📄 Завантажити PDF
        </button>
        <button
          onClick={() => downloadFile("docx")}
          className="bg-yellow-600 text-white px-4 py-2 rounded hover:bg-yellow-700 transition duration-300 ease-in-out"
        >
          📄 Завантажити DOCX
        </button>
        {formUrl && (
          <a
            href={formUrl}
            target="_blank"
            rel="noopener noreferrer"
            className="bg-green-600 text-white px-4 py-2 rounded hover:bg-green-700 transition duration-300 ease-in-out"
          >
            📝 Перейти до Google Форми
          </a>
        )}
        <button
          onClick={() => navigate("/")}
          className="bg-gray-500 text-white px-4 py-2 rounded hover:bg-gray-700 transition duration-300 ease-in-out"
        >
          ⬅ Назад
        </button>
      </div>
    </div>
  );
}
