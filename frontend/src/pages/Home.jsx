import { Link } from 'react-router-dom'
import { Search, FileText, Scale, ArrowRight, Database, Cpu, Shield } from 'lucide-react'
import { useEffect, useState } from 'react'
import { getIndexStatus } from '../services/api'

function Home() {
  const [indexStatus, setIndexStatus] = useState({ loaded: false, vector_count: 0 })

  useEffect(() => {
    getIndexStatus()
      .then(setIndexStatus)
      .catch(() => setIndexStatus({ loaded: false, vector_count: 0 }))
  }, [])

  return (
    <div className="min-h-screen">
      {/* Hero Section */}
      <section className="relative bg-gradient-to-br from-primary-600 via-primary-700 to-primary-800 dark:from-gray-800 dark:via-gray-900 dark:to-black overflow-hidden">
        {/* Background pattern */}
        <div className="absolute inset-0 opacity-10">
          <div className="absolute inset-0" style={{
            backgroundImage: `url("data:image/svg+xml,%3Csvg width='60' height='60' viewBox='0 0 60 60' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' fill-rule='evenodd'%3E%3Cg fill='%23D4AF37' fill-opacity='0.4'%3E%3Cpath d='M36 34v-4h-2v4h-4v2h4v4h2v-4h4v-2h-4zm0-30V0h-2v4h-4v2h4v4h2V6h4V4h-4zM6 34v-4H4v4H0v2h4v4h2v-4h4v-2H6zM6 4V0H4v4H0v2h4v4h2V6h4V4H6z'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E")`,
          }} />
        </div>

        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-24 lg:py-32">
          <div className="text-center">
            {/* Logo */}
            <div className="flex justify-center mb-8">
              <div className="p-4 bg-white/10 backdrop-blur-sm rounded-2xl">
                <Scale className="h-16 w-16 text-gold-500" />
              </div>
            </div>

            {/* Title */}
            <h1 className="text-4xl sm:text-5xl lg:text-6xl font-bold text-white font-serif mb-6">
              Case<span className="text-gold-500">Mind</span>
            </h1>

            {/* Tagline */}
            <p className="text-xl sm:text-2xl text-gray-200 max-w-3xl mx-auto mb-8">
              AI-Powered Pakistani Legal Research & Document Drafting
            </p>

            {/* Status badge */}
            <div className="flex justify-center mb-10">
              <div className={`inline-flex items-center gap-2 px-4 py-2 rounded-full text-sm ${
                indexStatus.loaded 
                  ? 'bg-green-500/20 text-green-300' 
                  : 'bg-yellow-500/20 text-yellow-300'
              }`}>
                <span className={`h-2 w-2 rounded-full ${
                  indexStatus.loaded ? 'bg-green-400' : 'bg-yellow-400'
                } animate-pulse`} />
                {indexStatus.loaded 
                  ? `${indexStatus.vector_count.toLocaleString()} cases indexed` 
                  : 'Backend connecting...'
                }
              </div>
            </div>

            {/* CTA Buttons */}
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <Link
                to="/research"
                className="inline-flex items-center justify-center gap-2 px-8 py-4 bg-gold-500 hover:bg-gold-400 text-primary-900 font-semibold rounded-xl transition-all transform hover:scale-105 shadow-lg"
              >
                <Search className="h-5 w-5" />
                Start Researching
                <ArrowRight className="h-5 w-5" />
              </Link>
              <Link
                to="/drafting"
                className="inline-flex items-center justify-center gap-2 px-8 py-4 bg-white/10 hover:bg-white/20 text-white font-semibold rounded-xl backdrop-blur-sm transition-all border border-white/20"
              >
                <FileText className="h-5 w-5" />
                Draft Documents
              </Link>
            </div>
          </div>
        </div>

        {/* Wave divider */}
        <div className="absolute bottom-0 left-0 right-0">
          <svg viewBox="0 0 1440 120" className="w-full h-auto fill-gray-50 dark:fill-gray-900">
            <path d="M0,64L48,69.3C96,75,192,85,288,80C384,75,480,53,576,48C672,43,768,53,864,69.3C960,85,1056,107,1152,101.3C1248,96,1344,64,1392,48L1440,32L1440,120L1392,120C1344,120,1248,120,1152,120C1056,120,960,120,864,120C768,120,672,120,576,120C480,120,384,120,288,120C192,120,96,120,48,120L0,120Z" />
          </svg>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-20 bg-gray-50 dark:bg-gray-900">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-3xl font-bold text-gray-900 dark:text-white mb-4">
              Two Powerful Features
            </h2>
            <p className="text-gray-600 dark:text-gray-400 max-w-2xl mx-auto">
              CaseMind separates legal research from document drafting to ensure accuracy and prevent AI hallucination.
            </p>
          </div>

          <div className="grid md:grid-cols-2 gap-8">
            {/* Research Card */}
            <Link
              to="/research"
              className="group bg-white dark:bg-gray-800 rounded-2xl p-8 shadow-lg hover:shadow-xl transition-all border border-gray-200 dark:border-gray-700 hover:border-primary-300 dark:hover:border-primary-600"
            >
              <div className="flex items-center gap-4 mb-6">
                <div className="p-3 bg-primary-100 dark:bg-primary-900/50 rounded-xl group-hover:bg-primary-200 dark:group-hover:bg-primary-800 transition-colors">
                  <Search className="h-8 w-8 text-primary-600 dark:text-primary-400" />
                </div>
                <h3 className="text-2xl font-bold text-gray-900 dark:text-white">
                  Legal Research
                </h3>
              </div>
              <p className="text-gray-600 dark:text-gray-400 mb-6">
                Search through Pakistani case law using natural language. Find relevant precedents 
                based on semantic similarity, filter by court, year, and matter type.
              </p>
              <ul className="space-y-2 text-sm text-gray-600 dark:text-gray-400">
                <li className="flex items-center gap-2">
                  <span className="h-1.5 w-1.5 bg-primary-500 rounded-full" />
                  Semantic search across 500k+ cases
                </li>
                <li className="flex items-center gap-2">
                  <span className="h-1.5 w-1.5 bg-primary-500 rounded-full" />
                  Filter by court, year, matter type
                </li>
                <li className="flex items-center gap-2">
                  <span className="h-1.5 w-1.5 bg-primary-500 rounded-full" />
                  AI-powered case summaries
                </li>
              </ul>
              <div className="mt-6 flex items-center text-primary-600 dark:text-primary-400 font-medium group-hover:gap-3 transition-all">
                Start Researching <ArrowRight className="h-5 w-5 ml-2" />
              </div>
            </Link>

            {/* Drafting Card */}
            <Link
              to="/drafting"
              className="group bg-white dark:bg-gray-800 rounded-2xl p-8 shadow-lg hover:shadow-xl transition-all border border-gray-200 dark:border-gray-700 hover:border-gold-300 dark:hover:border-gold-600"
            >
              <div className="flex items-center gap-4 mb-6">
                <div className="p-3 bg-gold-100 dark:bg-gold-900/30 rounded-xl group-hover:bg-gold-200 dark:group-hover:bg-gold-800/50 transition-colors">
                  <FileText className="h-8 w-8 text-gold-600 dark:text-gold-400" />
                </div>
                <h3 className="text-2xl font-bold text-gray-900 dark:text-white">
                  Document Drafting
                </h3>
              </div>
              <p className="text-gray-600 dark:text-gray-400 mb-6">
                Generate first-draft legal documents from your facts. Uses RAG on your content only - 
                never hallucinates from the case database.
              </p>
              <ul className="space-y-2 text-sm text-gray-600 dark:text-gray-400">
                <li className="flex items-center gap-2">
                  <span className="h-1.5 w-1.5 bg-gold-500 rounded-full" />
                  Writ petitions, legal notices, affidavits
                </li>
                <li className="flex items-center gap-2">
                  <span className="h-1.5 w-1.5 bg-gold-500 rounded-full" />
                  Based on YOUR facts only
                </li>
                <li className="flex items-center gap-2">
                  <span className="h-1.5 w-1.5 bg-gold-500 rounded-full" />
                  Professional legal formatting
                </li>
              </ul>
              <div className="mt-6 flex items-center text-gold-600 dark:text-gold-400 font-medium group-hover:gap-3 transition-all">
                Start Drafting <ArrowRight className="h-5 w-5 ml-2" />
              </div>
            </Link>
          </div>
        </div>
      </section>

      {/* How it Works Section */}
      <section className="py-20 bg-white dark:bg-gray-800">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-3xl font-bold text-gray-900 dark:text-white mb-4">
              Powered by RAG Technology
            </h2>
            <p className="text-gray-600 dark:text-gray-400 max-w-2xl mx-auto">
              Retrieval-Augmented Generation ensures accurate, grounded responses without hallucination.
            </p>
          </div>

          <div className="grid md:grid-cols-3 gap-8">
            <div className="text-center">
              <div className="inline-flex items-center justify-center h-16 w-16 bg-primary-100 dark:bg-primary-900/50 rounded-2xl mb-4">
                <Database className="h-8 w-8 text-primary-600 dark:text-primary-400" />
              </div>
              <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-2">
                1. Vector Database
              </h3>
              <p className="text-gray-600 dark:text-gray-400 text-sm">
                Cases are converted to embeddings and stored in FAISS for lightning-fast similarity search.
              </p>
            </div>

            <div className="text-center">
              <div className="inline-flex items-center justify-center h-16 w-16 bg-gold-100 dark:bg-gold-900/30 rounded-2xl mb-4">
                <Search className="h-8 w-8 text-gold-600 dark:text-gold-400" />
              </div>
              <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-2">
                2. Semantic Retrieval
              </h3>
              <p className="text-gray-600 dark:text-gray-400 text-sm">
                Your query is embedded and matched against cases by meaning, not just keywords.
              </p>
            </div>

            <div className="text-center">
              <div className="inline-flex items-center justify-center h-16 w-16 bg-green-100 dark:bg-green-900/30 rounded-2xl mb-4">
                <Cpu className="h-8 w-8 text-green-600 dark:text-green-400" />
              </div>
              <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-2">
                3. AI Generation
              </h3>
              <p className="text-gray-600 dark:text-gray-400 text-sm">
                Gemini AI generates summaries and drafts using only retrieved content as context.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-primary-600 dark:bg-gray-800 py-8">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <div className="flex items-center justify-center gap-2 mb-4">
            <Scale className="h-6 w-6 text-gold-500" />
            <span className="text-white font-semibold">CaseMind</span>
          </div>
          <p className="text-gray-300 text-sm">
            Academic Project | FAST University | 2026
          </p>
          <p className="text-gray-400 text-xs mt-2">
            This system provides research assistance only. Not legal advice.
          </p>
        </div>
      </footer>
    </div>
  )
}

export default Home

