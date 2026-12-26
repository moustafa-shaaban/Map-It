import axios from 'axios'

axios.defaults.xsrfCookieName = 'csrftoken';
axios.defaults.xsrfHeaderName = 'X-CSRFToken';

export const axiosClient = axios.create({
  baseURL: 'http://localhost:8000/api',
  timeout: 15000,
  withCredentials: true,
  withXSRFToken: true,
  headers: {
    Accept: 'application/json',
    'Content-Type': 'application/json',
  },
})

// Optional: configure authentication here.
// For example, add a request interceptor for JWT access tokens.

export default axiosClient