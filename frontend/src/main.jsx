import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import App from './App.jsx'
import './index.css'

/**
 * React entry point.
 * Bootstraps the React application and mounts it to the DOM's root element.
 * Applies global styles (index.css) and strict mode checks.
 */
createRoot(document.getElementById('root')).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
