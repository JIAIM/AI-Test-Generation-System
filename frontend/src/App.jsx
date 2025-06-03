import { Routes, Route } from "react-router-dom";
import UploadZone from "./components/UploadFile";
import ResultPage from "./components/ResultPage";

function App() {
  return (
    <Routes>
      {/* Головна сторінка з формою завантаження файлу */}
      <Route path="/" element={<UploadZone />} />
      {/* Сторінка з результатами після генерації тестів */}
      <Route path="/result" element={<ResultPage />} />
    </Routes>
  );
}

export default App;
