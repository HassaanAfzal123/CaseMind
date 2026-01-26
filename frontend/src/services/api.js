/**
 * API Service Layer
 * Handles all communication with the CaseMind FastAPI backend
 */

import axios from 'axios'

// Create axios instance with base config
const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 60000, // 60 seconds for AI operations
})

// Health check
export const checkHealth = async () => {
  const response = await api.get('/health')
  return response.data
}

// Index status
export const getIndexStatus = async () => {
  const response = await api.get('/api/index-status')
  return response.data
}

// Search cases
export const searchCases = async (query, topK = 10, filters = null) => {
  const response = await api.post('/api/search', {
    query,
    top_k: topK,
    filters,
  })
  return response.data
}

// Summarize case
export const summarizeCase = async (text, title = 'Case', length = 'medium') => {
  const response = await api.post('/api/summarize', {
    text,
    title,
    length,
  })
  return response.data
}

// Get document templates
export const getTemplates = async () => {
  const response = await api.get('/api/templates')
  return response.data
}

// Generate draft
export const generateDraft = async (documentType, facts, details = {}) => {
  const response = await api.post('/api/draft', {
    document_type: documentType,
    facts,
    details,
  })
  return response.data
}

export default api

