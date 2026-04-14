import axios from 'axios'

const BASE = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8001'
const api  = axios.create({ baseURL: BASE })

export const getFlights     = (direction = 'all') => api.get(`/api/flights/?direction=${direction}`)
export const refreshFlights = ()                  => api.get('/api/flights/refresh')

export const getCurrentWeather = () => api.get('/api/weather/current')
export const getWeatherHistory = (limit = 24) => api.get(`/api/weather/history?limit=${limit}`)
export const refreshWeather    = ()           => api.get('/api/weather/refresh')

export const getPredictions    = (limit = 100) => api.get(`/api/predictions/?limit=${limit}`)
export const getPredictionStats = ()           => api.get('/api/predictions/stats')
export const runPredictions    = ()            => api.post('/api/predictions/run')

export const planEscapeBoston = (payload) => api.post('/api/escape-boston/plan', payload)
export const chatEscapeBoston = (payload) => api.post('/api/escape-boston/chat', payload)
export const generateGuidancePlan = (payload) => api.post('/api/escape-boston/guidance-plan', payload)
