import React from 'react'
import UploadForm from './components/UploadForm'

function App() {
  return (
    <div className="min-h-screen bg-gray-50 py-12">
      <div className="max-w-2xl mx-auto">
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">PDF Translator</h1>
          <p className="text-gray-600">Upload a PDF and translate it to another language</p>
        </div>
        <UploadForm />
      </div>
    </div>
  )
}

export default App