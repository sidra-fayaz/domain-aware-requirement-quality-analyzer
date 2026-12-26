import { useState } from 'react'
import FileUpload from '../components/FileUpload'

function UploadPage() {
  const [selectedFile, setSelectedFile] = useState(null)
  const [domain, setDomain] = useState('Finance')

  const handleUpload = () => {
    if (!selectedFile) {
      alert('Please select a document first.')
      return
    }

    alert(`File selected: ${selectedFile.name}`)
  }

  return (
    <div className="min-h-screen bg-gray-50 px-6 py-12">
      <div className="mx-auto max-w-2xl rounded-xl bg-white p-8 shadow-md">

        <h1 className="text-3xl font-bold text-gray-900">
          ReqGuard
        </h1>

        <p className="mt-2 text-sm text-gray-500">
          Domain-Aware Requirements Quality Analyzer
        </p>

        <div className="mt-10">
          <h2 className="text-xl font-semibold">
            Analyze Your Requirements
          </h2>

          <p className="mt-2 text-gray-600">
            Upload your requirements document to get started.
          </p>
        </div>

        <div className="mt-8">
          <FileUpload onFileSelect={setSelectedFile} />
        </div>

        <div className="mt-6">
          <label className="mb-2 block font-medium">
            Select Domain
          </label>

          <select
            value={domain}
            onChange={(e) => setDomain(e.target.value)}
            className="w-full rounded-lg border border-gray-300 p-3"
          >
            <option value="Finance">Finance</option>
          </select>
        </div>

        <button
          onClick={handleUpload}
          disabled={!selectedFile}
          className="mt-8 w-full rounded-lg bg-blue-700 px-4 py-3 font-medium text-white hover:bg-blue-800 disabled:cursor-not-allowed disabled:opacity-50"
        >
          Upload Document
        </button>

      </div>
    </div>
  )
}

export default UploadPage