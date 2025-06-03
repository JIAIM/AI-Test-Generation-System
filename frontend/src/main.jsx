// Імпортуємо стилі з файлу index.css
import './index.css' 

// Імпортуємо бібліотеки React і ReactDOM
import React from "react"; 
import ReactDOM from "react-dom/client"; 

// Імпортуємо головний компонент додатку
import App from "./App"; 

// Імпортуємо BrowserRouter для маршрутизації у React
import { BrowserRouter } from "react-router-dom";

// Рендеримо додаток у DOM елемент з id "root"
ReactDOM.createRoot(document.getElementById("root")).render(
  <React.StrictMode> {/* Включаємо режим суворої перевірки для виявлення потенційних проблем */}
    <BrowserRouter> {/* Обгортаємо додаток у BrowserRouter для підтримки маршрутизації */}
      <App /> {/* Рендеримо компонент App */}
    </BrowserRouter>
  </React.StrictMode>
);
