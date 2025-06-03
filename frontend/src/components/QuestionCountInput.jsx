export function QuestionCountInput({ questionCount, onChange }) {
  return (
    <div className="mt-6">
      {/* Мітка для поля введення кількості запитань */}
      <label htmlFor="questionCount" className="block text-lg font-semibold mb-2">
        Кількість запитань:
      </label>
      <input
        id="questionCount"
        type="number"
        value={questionCount}
        onChange={onChange}
        className="py-2 px-3 rounded border border-black w-20 text-base text-black"
        min="1"
        max="50"
        step="1"
        placeholder="1-50"
      />
    </div>
  );
}
