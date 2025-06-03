import { useRef, useState } from "react";
import { BsFiletypePdf, BsFiletypeDocx, BsFiletypeTxt } from "react-icons/bs";
import { Button } from "./Buttons";
import { ErrorModal } from "./ErrorModal";

export function UploadArea({ onFileChange }) {
  const fileInputRef = useRef(null);
  const [isDragging, setIsDragging] = useState(false);
  const [selectedFileName, setSelectedFileName] = useState("");
  const [showErrorModal, setShowErrorModal] = useState(false);

  const allowedExtensions = [".pdf", ".docx", ".txt"];

  const isValidFileType = (fileName) => {
    const extension = fileName.slice(fileName.lastIndexOf(".")).toLowerCase();
    return allowedExtensions.includes(extension);
  };

  const handleButtonClick = () => {
    fileInputRef.current.click();
  };

  const handleDragOver = (e) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = () => {
    setIsDragging(false);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragging(false);

    const droppedFiles = e.dataTransfer.files;
    if (droppedFiles && droppedFiles.length > 0) {
      const file = droppedFiles[0];

      if (!isValidFileType(file.name)) {
        setShowErrorModal(true);
        return;
      }

      setSelectedFileName(file.name);
      onFileChange({ target: { files: droppedFiles } });
    }
  };

  const handleFileSelect = (e) => {
    const file = e.target.files[0];

    if (file) {
      if (!isValidFileType(file.name)) {
        setShowErrorModal(true);
        return;
      }

      setSelectedFileName(file.name);
      onFileChange(e);
    }
  };

  return (
    <div>
      <div
        className={`rounded-2xl p-10 flex flex-col items-center justify-center border-4 border-dashed 
        ${isDragging ? "border-orange-400 bg-blue-500" : "border-white bg-blue-600"} text-white transition`}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
      >
        <div className="flex gap-x-4">
          <BsFiletypeDocx size={64} />
          <BsFiletypePdf size={64} />
          <BsFiletypeTxt size={64} />
        </div>

        <input
          type="file"
          ref={fileInputRef}
          onChange={handleFileSelect}
          className="hidden"
        />

        <Button onClick={handleButtonClick} className="mt-4">
          Завантажити файл
        </Button>

        <p className="mt-2 text-center">або перетягніть файл сюди</p>

        {selectedFileName && (
          <p className="mt-2 text-2xs sm:text-sm">
            ✅ Завантажено файл: <strong>{selectedFileName}</strong>
          </p>
        )}
      </div>

      {showErrorModal && (
        <ErrorModal
          message="Підтримуються лише формати: .pdf, .docx, .txt"
          onClose={() => setShowErrorModal(false)}
        />
      )}
    </div>
  );
}
