import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { NoteInput } from "./NoteInput"; 
import { UploadArea } from "./UploadArea";
import { QuestionCountInput } from "./QuestionCountInput";
import { FeaturesList } from "./FeaturesList";
import { ErrorModal } from "./ErrorModal";
import { Button2 } from "./Buttons";

export default function UploadZone() {
  const [questionCount, setQuestionCount] = useState("");
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [errorMessage, setErrorMessage] = useState("");
  const [note, setNote] = useState("");

  const navigate = useNavigate();

  const closeModal = () => setErrorMessage("");

  const handleInputChange = (e) => {
    const value = e.target.value;
    if (value >= 1 && value <= 50) {
      setQuestionCount(value);
      setErrorMessage("");
    }
  };

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0];
    if (selectedFile) {
      setFile(selectedFile);
      setErrorMessage("");
    }
  };

  const handleGenerate = async () => {
    if (!file) {
      setErrorMessage("⚠️ Будь ласка, завантажте файл.");
      return;
    }

    if (!questionCount) {
      setErrorMessage("⚠️ Будь ласка, введіть кількість запитань.");
      return;
    }

    const formData = new FormData();
    formData.append("file", file);
    formData.append("questions", questionCount);
    formData.append("note", note);

    try {
      setLoading(true);
      const response = await fetch("http://localhost:10000/api/generate-quiz", {
        method: "POST",
        body: formData,
      });

      if (!response.ok) {
        throw new Error(`Помилка: ${response.statusText}`);
      }

      const data = await response.json();
      navigate("/result", {
        state: {
          quizData: data.tests,
          formUrl: data.form_url, 
        },
      });
    } catch (error) {
      setErrorMessage(
        "😢 Вибачте, трапилась помилка під час генерації тесту. Спробуйте знову або:\n" +
        "- оберіть меншу кількість запитань;\n" +
        "- завантажте менший файл;\n" +
        "- перевірте формат файлу (DOCX, PDF, TXT)."
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="mt-2 p-8 max-w-6xl mx-auto">
      <h1 className="text-2xl font-bold text-center mb-8 sm:text-3xl">
        Інтелектуальна система автоматичного створення тестів на основі рекомендованої літератури і інформаційних матеріалів освітніх компонентів
      </h1>

      <UploadArea onFileChange={handleFileChange} />
      <QuestionCountInput questionCount={questionCount} onChange={handleInputChange} />
      <NoteInput note={note} onChange={setNote} />
      {errorMessage && (
        <ErrorModal message={errorMessage} onClose={closeModal} />
      )}

      <div className="mt-6 flex justify-center">
        <Button2 onClick={handleGenerate}>Згенерувати</Button2>
      </div>

      {loading && (
        <div className="fixed top-0 left-0 w-full h-full bg-black opacity-90 flex items-center justify-center z-50 ">
          <div className="bg-white w-auto p-6 rounded shadow-lg opacity-100 flex flex-col items-center gap-4">
            <svg
              className="animate-spin h-10 w-10 text-blue-600"
              xmlns="http://www.w3.org/2000/svg"
              fill="none"
              viewBox="0 0 24 24"
            >
              <circle
                className="opacity-25"
                cx="12"
                cy="12"
                r="10"
                stroke="currentColor"
                strokeWidth="4"
              ></circle>
              <path
                className="opacity-75"
                fill="currentColor"
                d="M4 12a8 8 0 018-8v4a4 4 0 00-4 4H4z"
              ></path>
            </svg>
            <p className="font-semibold text-base sm:text-xl">Генерація... Будь ласка, зачекайте</p>
          </div>
        </div>
      )}

      <div className="mt-10 flex flex-col md:flex-row justify-between gap-10">
        <div className="max-w-lg">
          <p>
            Ви можете завантажити файли у форматах DOCX, PDF, або TXT, а також вибрати кількість запитань від 1 до 50. Програма автоматично згенерує тести на основі завантажених файлів і створить питання та варіанти відповідей.
          </p>
        </div>
        <FeaturesList />
      </div>
    </div>
  );
}
