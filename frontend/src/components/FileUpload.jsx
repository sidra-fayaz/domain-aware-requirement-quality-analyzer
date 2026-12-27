
import { useState } from 'react'

function FileUpload({ onFileSelect }) {
  const [file, setFile] = useState(null)
  const [error, setError] = useState('')

  const handleFileChange = (event) => {
    const selectedFile = event.target.files[0]

    if (!selectedFile) return

    const allowedExtensions = ['txt', 'docx']
    const extension = selectedFile.name.split('.').pop().toLowerCase()

    if (!allowedExtensions.includes(extension)) {
      setError('Only TXT and DOCX files are allowed.')
      setFile(null)
      onFileSelect(null)
      event.target.value = ''
      return
    }

    if (selectedFile.size > 5 * 1024 * 1024) {
      setError('File size must not exceed 5 MB.')
      setFile(null)
      onFileSelect(null)
      event.target.value = ''
      return
    }

    setError('')
    setFile(selectedFile)
    onFileSelect(selectedFile)
  }

  return (
    <div className="w-full">

      <label className="mb-2 block font-medium">
        Upload Requirements Document
      </label>

      <input
        type="file"
        accept=".txt,.docx"
        onChange={handleFileChange}
        className="w-full rounded-lg border border-gray-300 p-3"
      />

      {file && (
        <p className="mt-3 text-sm text-green-700">
          Selected: {file.name}
        </p>
      )}

      {error && (
        <p className="mt-3 text-sm text-red-600">
          {error}
        </p>
      )}

      <p className="mt-2 text-xs text-gray-500">
        Supported formats: TXT, DOCX. Maximum size: 5 MB.
      </p>

    </div>
  )
}

export default FileUpload
