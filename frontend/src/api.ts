import axios from 'axios'

const API_BASE_URL = 'http://localhost:8000'

export interface TranslateRequest {
  file: File
  source_lang: string
  target_lang: string
}

export const translatePDF = async (request: TranslateRequest): Promise<Blob> => {
  const formData = new FormData()
  formData.append('file', request.file)
  formData.append('source_lang', request.source_lang)
  formData.append('target_lang', request.target_lang)

  const response = await axios.post(`${API_BASE_URL}/translate`, formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
    responseType: 'blob',
  })

  return response.data
}