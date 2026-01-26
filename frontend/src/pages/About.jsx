import { Scale, Database, Search, Cpu, Code, Github, Linkedin, Mail } from 'lucide-react'
import Disclaimer from '../components/Disclaimer'

function About() {
  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900 py-12">
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <div className="text-center mb-12">
          <div className="flex justify-center mb-4">
            <div className="p-3 bg-primary-100 dark:bg-primary-900/50 rounded-xl">
              <Scale className="h-10 w-10 text-primary-600 dark:text-primary-400" />
            </div>
          </div>
          <h1 className="text-3xl font-bold text-gray-900 dark:text-white mb-2">
            About CaseMind
          </h1>
          <p className="text-gray-600 dark:text-gray-400">
            AI-Assisted Pakistani Legal Research System
          </p>
        </div>

        {/* Main Content */}
        <div className="space-y-8">
          {/* What is CaseMind */}
          <section className="bg-white dark:bg-gray-800 rounded-2xl p-6 shadow-sm border border-gray-200 dark:border-gray-700">
            <h2 className="text-xl font-semibold text-gray-900 dark:text-white mb-4">
              What is CaseMind?
            </h2>
            <p className="text-gray-600 dark:text-gray-400 leading-relaxed">
              CaseMind is an AI-powered legal research system designed specifically for Pakistani case law. 
              It enables lawyers, law students, and researchers to search through thousands of court cases 
              using natural language queries, and generate first-draft legal documents based on user-provided facts.
            </p>
            <p className="text-gray-600 dark:text-gray-400 leading-relaxed mt-4">
              The system is built as an academic project to demonstrate the practical application of 
              Retrieval-Augmented Generation (RAG) in the legal domain.
            </p>
          </section>

          {/* How RAG Works */}
          <section className="bg-white dark:bg-gray-800 rounded-2xl p-6 shadow-sm border border-gray-200 dark:border-gray-700">
            <h2 className="text-xl font-semibold text-gray-900 dark:text-white mb-4">
              How RAG Works
            </h2>
            <p className="text-gray-600 dark:text-gray-400 mb-6">
              Retrieval-Augmented Generation (RAG) combines the power of search with AI generation 
              to provide accurate, grounded responses.
            </p>
            
            <div className="grid sm:grid-cols-3 gap-6">
              <div className="text-center">
                <div className="inline-flex items-center justify-center h-12 w-12 bg-primary-100 dark:bg-primary-900/50 rounded-xl mb-3">
                  <Database className="h-6 w-6 text-primary-600 dark:text-primary-400" />
                </div>
                <h3 className="font-medium text-gray-900 dark:text-white mb-2">1. Indexing</h3>
                <p className="text-sm text-gray-600 dark:text-gray-400">
                  Cases are converted to vector embeddings and stored in a FAISS index for fast similarity search.
                </p>
              </div>
              
              <div className="text-center">
                <div className="inline-flex items-center justify-center h-12 w-12 bg-gold-100 dark:bg-gold-900/30 rounded-xl mb-3">
                  <Search className="h-6 w-6 text-gold-600 dark:text-gold-400" />
                </div>
                <h3 className="font-medium text-gray-900 dark:text-white mb-2">2. Retrieval</h3>
                <p className="text-sm text-gray-600 dark:text-gray-400">
                  Your query is embedded and matched against the index to find semantically similar cases.
                </p>
              </div>
              
              <div className="text-center">
                <div className="inline-flex items-center justify-center h-12 w-12 bg-green-100 dark:bg-green-900/30 rounded-xl mb-3">
                  <Cpu className="h-6 w-6 text-green-600 dark:text-green-400" />
                </div>
                <h3 className="font-medium text-gray-900 dark:text-white mb-2">3. Generation</h3>
                <p className="text-sm text-gray-600 dark:text-gray-400">
                  AI generates summaries or drafts using only the retrieved content as context.
                </p>
              </div>
            </div>
          </section>

          {/* Tech Stack */}
          <section className="bg-white dark:bg-gray-800 rounded-2xl p-6 shadow-sm border border-gray-200 dark:border-gray-700">
            <h2 className="text-xl font-semibold text-gray-900 dark:text-white mb-4">
              Technology Stack
            </h2>
            
            <div className="grid sm:grid-cols-2 gap-4">
              <div>
                <h3 className="font-medium text-gray-900 dark:text-white mb-2 flex items-center gap-2">
                  <Code className="h-4 w-4 text-primary-500" />
                  Backend
                </h3>
                <ul className="space-y-1 text-sm text-gray-600 dark:text-gray-400">
                  <li>• Python 3.10+</li>
                  <li>• FastAPI (REST API)</li>
                  <li>• FAISS (Vector Search)</li>
                  <li>• Google Gemini (AI)</li>
                  <li>• Pydantic (Validation)</li>
                </ul>
              </div>
              
              <div>
                <h3 className="font-medium text-gray-900 dark:text-white mb-2 flex items-center gap-2">
                  <Code className="h-4 w-4 text-gold-500" />
                  Frontend
                </h3>
                <ul className="space-y-1 text-sm text-gray-600 dark:text-gray-400">
                  <li>• React 18 + Vite</li>
                  <li>• Tailwind CSS</li>
                  <li>• React Router</li>
                  <li>• Axios</li>
                  <li>• Lucide Icons</li>
                </ul>
              </div>
            </div>
          </section>

          {/* Features */}
          <section className="bg-white dark:bg-gray-800 rounded-2xl p-6 shadow-sm border border-gray-200 dark:border-gray-700">
            <h2 className="text-xl font-semibold text-gray-900 dark:text-white mb-4">
              Key Features
            </h2>
            
            <div className="space-y-4">
              <div className="flex gap-4">
                <div className="flex-shrink-0 h-8 w-8 bg-primary-100 dark:bg-primary-900/50 rounded-lg flex items-center justify-center">
                  <Search className="h-4 w-4 text-primary-600 dark:text-primary-400" />
                </div>
                <div>
                  <h3 className="font-medium text-gray-900 dark:text-white">Semantic Search</h3>
                  <p className="text-sm text-gray-600 dark:text-gray-400">
                    Search by meaning, not just keywords. Find relevant cases even with different phrasing.
                  </p>
                </div>
              </div>
              
              <div className="flex gap-4">
                <div className="flex-shrink-0 h-8 w-8 bg-gold-100 dark:bg-gold-900/30 rounded-lg flex items-center justify-center">
                  <Scale className="h-4 w-4 text-gold-600 dark:text-gold-400" />
                </div>
                <div>
                  <h3 className="font-medium text-gray-900 dark:text-white">Metadata Filtering</h3>
                  <p className="text-sm text-gray-600 dark:text-gray-400">
                    Filter by court, year, and matter type to narrow down your search.
                  </p>
                </div>
              </div>
              
              <div className="flex gap-4">
                <div className="flex-shrink-0 h-8 w-8 bg-green-100 dark:bg-green-900/30 rounded-lg flex items-center justify-center">
                  <Cpu className="h-4 w-4 text-green-600 dark:text-green-400" />
                </div>
                <div>
                  <h3 className="font-medium text-gray-900 dark:text-white">AI Summarization</h3>
                  <p className="text-sm text-gray-600 dark:text-gray-400">
                    Get AI-generated summaries of cases, extracting key facts and holdings.
                  </p>
                </div>
              </div>
              
              <div className="flex gap-4">
                <div className="flex-shrink-0 h-8 w-8 bg-purple-100 dark:bg-purple-900/30 rounded-lg flex items-center justify-center">
                  <Database className="h-4 w-4 text-purple-600 dark:text-purple-400" />
                </div>
                <div>
                  <h3 className="font-medium text-gray-900 dark:text-white">Document Drafting</h3>
                  <p className="text-sm text-gray-600 dark:text-gray-400">
                    Generate first-draft legal documents based on your facts only - no case database injection.
                  </p>
                </div>
              </div>
            </div>
          </section>

          {/* Disclaimer */}
          <Disclaimer />

          {/* Credits */}
          <section className="bg-white dark:bg-gray-800 rounded-2xl p-6 shadow-sm border border-gray-200 dark:border-gray-700">
            <h2 className="text-xl font-semibold text-gray-900 dark:text-white mb-4">
              Credits
            </h2>
            <p className="text-gray-600 dark:text-gray-400 mb-4">
              This project was developed as a final year academic project at FAST University.
            </p>
            <div className="flex flex-wrap gap-4">
              <a
                href="#"
                className="inline-flex items-center gap-2 px-4 py-2 bg-gray-100 dark:bg-gray-700 hover:bg-gray-200 dark:hover:bg-gray-600 rounded-lg text-gray-700 dark:text-gray-300 transition-colors"
              >
                <Github className="h-5 w-5" />
                GitHub
              </a>
              <a
                href="#"
                className="inline-flex items-center gap-2 px-4 py-2 bg-gray-100 dark:bg-gray-700 hover:bg-gray-200 dark:hover:bg-gray-600 rounded-lg text-gray-700 dark:text-gray-300 transition-colors"
              >
                <Linkedin className="h-5 w-5" />
                LinkedIn
              </a>
              <a
                href="#"
                className="inline-flex items-center gap-2 px-4 py-2 bg-gray-100 dark:bg-gray-700 hover:bg-gray-200 dark:hover:bg-gray-600 rounded-lg text-gray-700 dark:text-gray-300 transition-colors"
              >
                <Mail className="h-5 w-5" />
                Contact
              </a>
            </div>
          </section>
        </div>
      </div>
    </div>
  )
}

export default About

