import React from "react";
// Компонент для введення додаткової примітки до файлу
export function NoteInput({ note, onChange }) {
  return (
    <div className="mt-6">
      <label htmlFor="note" className="block text-lg font-semibold mb-2">
        Примітка до файлу (необов’язково):
      </label>
      <textarea
        id="note"
        value={note}
        onChange={(e) => onChange(e.target.value)}
        rows={4}
        className="w-full p-3 border rounded-lg"
        placeholder="Наприклад: зроби тести по темі 'Системи числення'     Залиште це поле пустим і тоді тести будуть згенеровані по повному змісту файлу"
      />
    </div>
  );
}
