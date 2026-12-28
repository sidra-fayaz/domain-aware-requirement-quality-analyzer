
import { useState } from 'react'
import FileUpload from '../components/FileUpload'

function UploadPage() {
  const [selectedFile, setSelectedFile] = useState(null)
  const [domain, setDomain] = useState('Finance')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [uploadResult, setUploadResult] = useState(null)
  const [analysisResult, setAnalysisResult] = useState(null)

  const handleUpload = async () => {
    if (!selectedFile) {
      setError('Please select a document first.')
      return
    }

    setLoading(true)
    setError('')
    setUploadResult(null)
    setAnalysisResult(null)

    try {
      // Step 1: Upload document
      const formData = new FormData()
      formData.append('file', selectedFile)

      const uploadResponse = await fetch(
        'http://127.0.0.1:8000/api/upload',
        {
          method: 'POST',
          body: formData,
        }
      )

      const uploadData = await uploadResponse.json()

      if (!uploadResponse.ok) {
        throw new Error(uploadData.detail || 'Upload failed.')
      }

      setUploadResult(uploadData)

      // Step 2: Send extracted requirements for analysis
      const requirements = uploadData.requirements.map((item) => ({
        db_id: item.db_id,
        requirement_id: item.requirement_id,
        text: item.text,
      }))

      const analysisResponse = await fetch(
        'http://127.0.0.1:8000/api/analyze/all',
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify(requirements),
        }
      )

      const analysisData = await analysisResponse.json()

      if (!analysisResponse.ok) {
        throw new Error(
          analysisData.detail || 'Analysis failed.'
        )
      }

      setAnalysisResult(analysisData)

    } catch (err) {
      setError(err.message || 'Unable to connect to the backend.')
    } finally {
      setLoading(false)
    }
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
          <FileUpload
            onFileSelect={(file) => {
              setSelectedFile(file)
              setError('')
              setUploadResult(null)
              setAnalysisResult(null)
            }}
          />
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
          disabled={!selectedFile || loading}
          className="mt-8 w-full rounded-lg bg-blue-700 px-4 py-3 font-medium text-white hover:bg-blue-800 disabled:cursor-not-allowed disabled:opacity-50"
        >
          {loading ? 'Analyzing...' : 'Upload & Analyze'}
        </button>

        {loading && (
          <p className="mt-4 text-center text-blue-700">
            Uploading document and analyzing requirements...
          </p>
        )}

        {error && (
          <div className="mt-4 rounded-lg bg-red-50 p-4 text-sm text-red-700">
            {error}
          </div>
        )}

        {uploadResult && (
          <div className="mt-8 rounded-lg border border-green-200 bg-green-50 p-5">

            <h2 className="text-lg font-semibold text-green-800">
              Document Uploaded Successfully
            </h2>

            <p className="mt-2 text-sm text-gray-700">
              Filename: {uploadResult.filename}
            </p>

            <p className="text-sm text-gray-700">
              File type: {uploadResult.file_type.toUpperCase()}
            </p>

            <h3 className="mt-5 font-semibold text-gray-800">
              Extracted Text Blocks
            </h3>

            <div className="mt-3 space-y-3">
              {uploadResult.blocks.map((block, index) => (
                <div
                  key={index}
                  className="rounded-lg border border-gray-200 bg-white p-3"
                >
                  <p className="mb-1 text-xs font-semibold text-gray-500">
                    Block {index + 1}
                  </p>

                  <p className="text-sm text-gray-800">
                    {block.text}
                  </p>
                </div>
              ))}
            </div>

          </div>
        )}

        {analysisResult !== null && (
          <div className="mt-8 rounded-lg border border-blue-200 bg-white p-5">

            <h2 className="text-lg font-semibold text-gray-900">
              Analysis Results
            </h2>

            {analysisResult.length === 0 ? (
              <p className="mt-3 text-green-700">
                No atomicity or ambiguity issues detected.
              </p>
            ) : (
              <div className="mt-4 space-y-4">
                {analysisResult.map((finding, index) => (
                  <div
                    key={index}
                    className="rounded-lg border border-gray-200 p-4"
                  >
                    <p className="font-semibold text-gray-800">
                      {finding.requirement_id}
                    </p>

                    <p className="mt-1 text-sm font-medium text-red-700">
                      Issue: {finding.issue_type}
                    </p>

                    <p className="mt-2 text-sm text-gray-700">
                      {finding.explanation}
                    </p>
                  </div>
                ))}
              </div>
            )}

          </div>
        )}

      </div>
    </div>
  )
}

export default UploadPage
