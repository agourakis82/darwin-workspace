/** @type {import('next').NextConfig} */
const nextConfig = {
  output: 'standalone',
  reactStrictMode: true,
  eslint: {
    ignoreDuringBuilds: true,
  },
  typescript: {
    ignoreBuildErrors: true,
  },
  experimental: {
    typedRoutes: false,
  },

  // DARWIN Backend Proxy Configuration - Cloud Run
  async rewrites() {
    // Use Cloud Run backend URL
    const backendUrl = process.env.NEXT_PUBLIC_API_URL || 'https://darwin-backend-862291807500.us-central1.run.app';

    return [
      // DARWIN API routes redirect to Cloud Run backend
      {
        source: '/api/darwin/:path*',
        destination: `${backendUrl}/api/v1/:path*`
      },

      // AutoGen Research Team endpoints
      {
        source: '/api/research-team/:path*',
        destination: `${backendUrl}/research-team/:path*`
      },

      // JAX Ultra-Performance endpoints
      {
        source: '/api/ultra-performance/:path*',
        destination: `${backendUrl}/ultra-performance/:path*`
      },

      // Health check redirect
      {
        source: '/api/health',
        destination: `${backendUrl}/health`
      },

      // RAG endpoints redirect
      {
        source: '/api/rag/:path*',
        destination: `${backendUrl}/api/v1/rag-plus/:path*`
      },

      // Multi-AI Hub redirect
      {
        source: '/api/multi-ai/:path*',
        destination: `${backendUrl}/api/v1/multi-ai/:path*`
      },

      // KEC Metrics redirect
      {
        source: '/api/kec-metrics/:path*',
        destination: `${backendUrl}/api/v1/kec-metrics/:path*`
      },

      // Tree Search redirect
      {
        source: '/api/tree-search/:path*',
        destination: `${backendUrl}/api/v1/tree-search/:path*`
      },

      // Knowledge Graph redirect
      {
        source: '/api/knowledge-graph/:path*',
        destination: `${backendUrl}/api/v1/knowledge-graph/:path*`
      },

      // Discovery redirect
      {
        source: '/api/discovery/:path*',
        destination: `${backendUrl}/api/v1/discovery/:path*`
      },

      // Contracts redirect
      {
        source: '/api/contracts/:path*',
        destination: `${backendUrl}/api/v1/contracts/:path*`
      },

      // PUCT redirect (legacy compatibility)
      {
        source: '/api/puct',
        destination: `${backendUrl}/api/v1/tree-search/puct`
      }
    ]
  },

  // Headers for CORS and API calls
  async headers() {
    return [
      {
        source: '/api/:path*',
        headers: [
          { key: 'Access-Control-Allow-Origin', value: '*' },
          { key: 'Access-Control-Allow-Methods', value: 'GET,POST,PUT,DELETE,OPTIONS' },
          { key: 'Access-Control-Allow-Headers', value: 'X-Requested-With,content-type,Authorization,X-API-KEY' },
        ],
      },
    ]
  }
}

module.exports = nextConfig
