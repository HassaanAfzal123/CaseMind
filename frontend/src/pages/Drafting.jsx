import { useState, useEffect } from 'react'
import { FileText, ChevronRight, ChevronLeft, Copy, Download, Check, AlertTriangle } from 'lucide-react'
import ReactMarkdown from 'react-markdown'
import Disclaimer from '../components/Disclaimer'
import LoadingSpinner from '../components/LoadingSpinner'
import { getTemplates, generateDraft } from '../services/api'

const STEPS = ['Select Type', 'Enter Facts', 'Add Details', 'Generate']

function Drafting() {
  const [step, setStep] = useState(0)
  const [templates, setTemplates] = useState([])
  const [selectedTemplate, setSelectedTemplate] = useState(null)
  const [facts, setFacts] = useState('')
  const [details, setDetails] = useState({
    client_name: '',
    client_address: '',
    recipient_name: '',
    recipient_address: '',
  })
  const [draft, setDraft] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [copied, setCopied] = useState(false)

  // Load templates on mount
  useEffect(() => {
    getTemplates()
      .then(setTemplates)
      .catch((err) => {
        console.error('Failed to load templates:', err)
        // Fallback templates if API fails
        setTemplates([
          { type: 'legal_notice', title: 'Legal Notice', description: 'Formal notice before legal proceedings' },
          { type: 'writ_petition', title: 'Writ Petition', description: 'Constitutional petition under Article 199' },
          { type: 'affidavit', title: 'Affidavit', description: 'Sworn statement of facts' },
        ])
      })
  }, [])

  const handleGenerate = async () => {
    setError(null)
    setLoading(true)

    try {
      const response = await generateDraft(selectedTemplate.type, facts, details)
      setDraft(response.draft)
      setStep(3)
    } catch (err) {
      console.error('Draft generation error:', err)
      setError(err.response?.data?.detail || err.message || 'Draft generation failed')
    } finally {
      setLoading(false)
    }
  }

  const handleCopy = async () => {
    await navigator.clipboard.writeText(draft)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  const handleDownload = () => {
    const blob = new Blob([draft], { type: 'text/markdown' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `${selectedTemplate.type}_draft.md`
    a.click()
    URL.revokeObjectURL(url)
  }

  const canProceed = () => {
    switch (step) {
      case 0: return selectedTemplate !== null
      case 1: return facts.trim().length > 50
      case 2: return true // Details are optional
      default: return false
    }
  }

  const nextStep = () => {
    if (step === 2) {
      handleGenerate()
    } else {
      setStep(step + 1)
    }
  }

  const prevStep = () => setStep(step - 1)

  const startOver = () => {
    setStep(0)
    setSelectedTemplate(null)
    setFacts('')
    setDetails({ client_name: '', client_address: '', recipient_name: '', recipient_address: '' })
    setDraft('')
    setError(null)
  }

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900 py-8">
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold text-gray-900 dark:text-white mb-2">
            Document Drafting
          </h1>
          <p className="text-gray-600 dark:text-gray-400">
            Generate first-draft legal documents from your facts
          </p>
        </div>

        {/* Disclaimer */}
        <div className="mb-8">
          <Disclaimer />
        </div>

        {/* Progress Steps */}
        <div className="mb-8">
          <div className="flex items-center justify-between">
            {STEPS.map((stepName, index) => (
              <div key={stepName} className="flex items-center">
                <div className={`flex items-center justify-center h-10 w-10 rounded-full font-semibold text-sm transition-colors ${
                  index < step
                    ? 'bg-green-500 text-white'
                    : index === step
                    ? 'bg-primary-600 text-white'
                    : 'bg-gray-200 dark:bg-gray-700 text-gray-500 dark:text-gray-400'
                }`}>
                  {index < step ? <Check className="h-5 w-5" /> : index + 1}
                </div>
                <span className={`ml-2 text-sm font-medium hidden sm:block ${
                  index <= step ? 'text-gray-900 dark:text-white' : 'text-gray-500 dark:text-gray-400'
                }`}>
                  {stepName}
                </span>
                {index < STEPS.length - 1 && (
                  <ChevronRight className="h-5 w-5 mx-2 text-gray-300 dark:text-gray-600" />
                )}
              </div>
            ))}
          </div>
        </div>

        {/* Error Message */}
        {error && (
          <div className="mb-6 p-4 bg-red-50 dark:bg-red-900/30 border border-red-200 dark:border-red-800 rounded-xl flex items-start gap-3">
            <AlertTriangle className="h-5 w-5 text-red-600 dark:text-red-400 flex-shrink-0 mt-0.5" />
            <div>
              <p className="text-red-700 dark:text-red-300 font-medium">Generation Failed</p>
              <p className="text-red-600 dark:text-red-400 text-sm mt-1">{error}</p>
              <p className="text-red-500 dark:text-red-500 text-xs mt-2">
                This may be due to API rate limits. Wait 30 seconds and try again.
              </p>
            </div>
          </div>
        )}

        {/* Step Content */}
        <div className="bg-white dark:bg-gray-800 rounded-2xl shadow-lg border border-gray-200 dark:border-gray-700 p-6">
          {/* Step 0: Select Template */}
          {step === 0 && (
            <div>
              <h2 className="text-xl font-semibold text-gray-900 dark:text-white mb-4">
                Select Document Type
              </h2>
              <div className="grid sm:grid-cols-2 gap-4">
                {templates.map((template) => (
                  <button
                    key={template.type}
                    onClick={() => setSelectedTemplate(template)}
                    className={`p-4 rounded-xl border-2 text-left transition-all ${
                      selectedTemplate?.type === template.type
                        ? 'border-primary-500 bg-primary-50 dark:bg-primary-900/30'
                        : 'border-gray-200 dark:border-gray-700 hover:border-primary-300 dark:hover:border-primary-600'
                    }`}
                  >
                    <div className="flex items-center gap-3 mb-2">
                      <FileText className={`h-6 w-6 ${
                        selectedTemplate?.type === template.type 
                          ? 'text-primary-600 dark:text-primary-400' 
                          : 'text-gray-400'
                      }`} />
                      <h3 className="font-semibold text-gray-900 dark:text-white">
                        {template.title}
                      </h3>
                    </div>
                    <p className="text-sm text-gray-600 dark:text-gray-400">
                      {template.description}
                    </p>
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Step 1: Enter Facts */}
          {step === 1 && (
            <div>
              <h2 className="text-xl font-semibold text-gray-900 dark:text-white mb-2">
                Enter Your Facts
              </h2>
              <p className="text-gray-600 dark:text-gray-400 text-sm mb-4">
                Describe the facts of your case in detail. Include dates, names, amounts, and any relevant information.
              </p>
              <textarea
                value={facts}
                onChange={(e) => setFacts(e.target.value)}
                placeholder="Example:
My client, Muhammad Hassan, is a shopkeeper in Lahore. He supplied electronic goods worth Rs. 300,000 to Kamran Electronics on 10th November 2025.

The payment terms were 15 days from delivery. The goods were delivered and received, acknowledged by signed receipt.

Despite the payment being due on 25th November 2025, and multiple phone calls and WhatsApp messages, Kamran Electronics has not paid..."
                className="w-full h-64 p-4 border border-gray-300 dark:border-gray-600 rounded-xl bg-white dark:bg-gray-900 text-gray-900 dark:text-white resize-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500 outline-none"
              />
              <div className="mt-2 text-sm text-gray-500 dark:text-gray-400">
                {facts.length} characters ({facts.length < 50 ? 'minimum 50 required' : '✓ sufficient'})
              </div>
            </div>
          )}

          {/* Step 2: Add Details */}
          {step === 2 && (
            <div>
              <h2 className="text-xl font-semibold text-gray-900 dark:text-white mb-2">
                Additional Details
              </h2>
              <p className="text-gray-600 dark:text-gray-400 text-sm mb-4">
                Provide party names and addresses. These fields are optional.
              </p>
              <div className="grid sm:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                    Client/Petitioner Name
                  </label>
                  <input
                    type="text"
                    value={details.client_name}
                    onChange={(e) => setDetails({ ...details, client_name: e.target.value })}
                    placeholder="Muhammad Hassan"
                    className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-900 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-primary-500 outline-none"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                    Client/Petitioner Address
                  </label>
                  <input
                    type="text"
                    value={details.client_address}
                    onChange={(e) => setDetails({ ...details, client_address: e.target.value })}
                    placeholder="Shop #45, Anarkali Bazaar, Lahore"
                    className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-900 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-primary-500 outline-none"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                    Recipient/Respondent Name
                  </label>
                  <input
                    type="text"
                    value={details.recipient_name}
                    onChange={(e) => setDetails({ ...details, recipient_name: e.target.value })}
                    placeholder="Kamran Electronics"
                    className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-900 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-primary-500 outline-none"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                    Recipient/Respondent Address
                  </label>
                  <input
                    type="text"
                    value={details.recipient_address}
                    onChange={(e) => setDetails({ ...details, recipient_address: e.target.value })}
                    placeholder="123 Hall Road, Lahore"
                    className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-900 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-primary-500 outline-none"
                  />
                </div>
              </div>
            </div>
          )}

          {/* Step 3: Generated Draft */}
          {step === 3 && draft && (
            <div>
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-xl font-semibold text-gray-900 dark:text-white">
                  Generated Draft
                </h2>
                <div className="flex gap-2">
                  <button
                    onClick={handleCopy}
                    className="inline-flex items-center gap-2 px-4 py-2 bg-gray-100 dark:bg-gray-700 hover:bg-gray-200 dark:hover:bg-gray-600 text-gray-700 dark:text-gray-300 rounded-lg transition-colors"
                  >
                    {copied ? <Check className="h-4 w-4" /> : <Copy className="h-4 w-4" />}
                    {copied ? 'Copied!' : 'Copy'}
                  </button>
                  <button
                    onClick={handleDownload}
                    className="inline-flex items-center gap-2 px-4 py-2 bg-primary-600 hover:bg-primary-700 text-white rounded-lg transition-colors"
                  >
                    <Download className="h-4 w-4" />
                    Download
                  </button>
                </div>
              </div>
              
              <Disclaimer compact />
              
              <div className="mt-4 bg-gray-50 dark:bg-gray-900 rounded-xl p-6 border border-gray-200 dark:border-gray-700 max-h-[500px] overflow-y-auto markdown-content">
                <ReactMarkdown>{draft}</ReactMarkdown>
              </div>
            </div>
          )}

          {/* Loading State */}
          {loading && (
            <LoadingSpinner message="Generating your draft... This may take a minute." />
          )}

          {/* Navigation Buttons */}
          {!loading && step < 3 && (
            <div className="flex justify-between mt-6 pt-6 border-t border-gray-200 dark:border-gray-700">
              <button
                onClick={prevStep}
                disabled={step === 0}
                className="inline-flex items-center gap-2 px-6 py-2 border border-gray-300 dark:border-gray-600 rounded-lg text-gray-700 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
              >
                <ChevronLeft className="h-5 w-5" />
                Back
              </button>
              <button
                onClick={nextStep}
                disabled={!canProceed()}
                className="inline-flex items-center gap-2 px-6 py-2 bg-primary-600 hover:bg-primary-700 disabled:bg-gray-400 text-white rounded-lg disabled:cursor-not-allowed transition-colors"
              >
                {step === 2 ? 'Generate Draft' : 'Next'}
                <ChevronRight className="h-5 w-5" />
              </button>
            </div>
          )}

          {/* Start Over Button */}
          {step === 3 && (
            <div className="mt-6 pt-6 border-t border-gray-200 dark:border-gray-700">
              <button
                onClick={startOver}
                className="w-full py-3 border border-gray-300 dark:border-gray-600 rounded-lg text-gray-700 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-700 transition-colors"
              >
                Start New Draft
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default Drafting

