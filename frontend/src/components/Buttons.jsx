// Кнопка з білим фоном і синім текстом — універсальна, можна передати додаткові стилі через className
export function Button({ children, onClick, className=""}) {
    return (
      <button
        onClick={onClick}
        className={`bg-white text-blue-600 px-9 py-2 rounded shadow font-semibold hover:bg-[#FF9233] hover:text-white transition duration-300 ease-in-out ${className}`}>
        {children}
      </button>
    );
}
// Кнопка з синім фоном — стилізована версія без можливості змінити клас 
export function Button2({ children, onClick}) {
  return (
    <button
      onClick={onClick}
      className={`bg-blue-600 text-white px-14 py-2 rounded shadow font-semibold hover:bg-[#FF9233] hover:text-white transition duration-300 ease-in-out `}>
      {children}
    </button>
  );
}