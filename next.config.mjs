/** @type {import('next').NextConfig} */
const nextConfig = {
  output: 'standalone',
  reactStrictMode: true,
  experimental: {
    typedRoutes: false,
  },
  
  // DARWIN Backend Proxy Configuration
  async rewrites() {
    return [
      // DARWIN API routes redirect to port 8090
      {
        source: '/api/darwin/:path*',
        destination: 'http://localhost:8091/api/v1/:path*'
      },
      
      // AutoGen Research Team endpoints
      {
        source: '/api/research-team/:path*',
        destination: 'http://localhost:8091/research-team/:path*'
      },
      
      // JAX Ultra-Performance endpoints
      {
        source: '/api/ultra-performance/:path*',
        destination: 'http://localhost:8091/ultra-performance/:path*'
      },
      
      // Health check redirect
      {
        source: '/api/health',
        destination: 'http://localhost:8091/api/v1/health'
      },
      
      // RAG endpoints redirect
      {
        source: '/api/rag/:path*',
        destination: 'http://localhost:8091/api/v1/rag-plus/:path*'
      },
      
      // Multi-AI Hub redirect
      {
        source: '/api/multi-ai/:path*',
        destination: 'http://localhost:8091/api/v1/multi-ai/:path*'
      },
      
      // KEC Metrics redirect
      {
        source: '/api/kec-metrics/:path*',
        destination: 'http://localhost:8091/api/v1/kec-metrics/:path*'
      },
      
      // Tree Search redirect
      {
        source: '/api/tree-search/:path*',
        destination: 'http://localhost:8091/api/v1/tree-search/:path*'
      },
      
      // Knowledge Graph redirect
      {
        source: '/api/knowledge-graph/:path*',
        destination: 'http://localhost:8091/api/v1/knowledge-graph/:path*'
      },
      
      // Discovery redirect
      {
        source: '/api/discovery/:path*',
        destination: 'http://localhost:8091/api/v1/discovery/:path*'
      },
      
      // Contracts redirect
      {
        source: '/api/contracts/:path*',
        destination: 'http://localhost:8091/api/v1/contracts/:path*'
      },
      
      // PUCT redirect (legacy compatibility)
      {
        source: '/api/puct',
        destination: 'http://localhost:8091/api/v1/tree-search/puct'
      },
      
      // Plugin System endpoints
      {
        source: '/api/plugins/:path*',
        destination: 'http://localhost:8091/api/v1/plugins/:path*'
      },
      
      // Psychiatry Plugin endpoints
      {
        source: '/api/psychiatry/:path*',
        destination: 'http://localhost:8091/api/v1/plugins/psychiatry/:path*'
      },
      
      // Internal Medicine Plugin endpoints
      {
        source: '/api/internal-medicine/:path*',
        destination: 'http://localhost:8091/api/v1/plugins/internal-medicine/:path*'
      },
      
      // Heliobiology Plugin endpoints
      {
        source: '/api/heliobiology/:path*',
        destination: 'http://localhost:8091/api/v1/plugins/heliobiology/:path*'
      },
      
      // Complex Systems Plugin endpoints
      {
        source: '/api/complex-systems/:path*',
        destination: 'http://localhost:8091/api/v1/plugins/complex-systems/:path*'
      },
      
      // Philosophy Plugin endpoints
      {
        source: '/api/philosophy/:path*',
        destination: 'http://localhost:8091/api/v1/plugins/philosophy/:path*'
      },
      
      // HuggingFace Plugin endpoints
      {
        source: '/api/huggingface/:path*',
        destination: 'http://localhost:8091/api/v1/plugins/huggingface/:path*'
      },
      
      // Meta-Discovery Plugin endpoints (REVOLUTIONARY)
      {
        source: '/api/meta-discovery/:path*',
        destination: 'http://localhost:8091/api/v1/plugins/meta_discovery/:path*'
      },
      
      // Q1 Scholar Plugin endpoints
      {
        source: '/api/q1-scholar/:path*',
        destination: 'http://localhost:8091/api/v1/plugins/q1_scholar/:path*'
      },
      
      // Biomaterials Plugin endpoints (existing)
      {
        source: '/api/biomaterials/:path*',
        destination: 'http://localhost:8091/api/v1/plugins/biomaterials/:path*'
      },
      
      // Chemistry Plugin endpoints (existing)
      {
        source: '/api/chemistry/:path*',
        destination: 'http://localhost:8091/api/v1/plugins/chemistry/:path*'
      },
      
      // Physics Plugin endpoints (existing)
      {
        source: '/api/physics/:path*',
        destination: 'http://localhost:8091/api/v1/plugins/physics/:path*'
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
      {
        source: '/',
        headers: [
          {
            key: 'Cache-Control',
            value: 'no-store, max-age=0',
          },
        ],
      },
    ]
  },

  images: {
    remotePatterns: [
      {
        protocol: "https",
        hostname: "**",
      },
      {
        protocol: "http",
        hostname: "**",
      },
    ],
  },

  webpack: (config, options) => {
    config.devtool = process.env.NODE_ENV === "production" ? "source-map" : false;
    config.optimization = {
      ...config.optimization,
      minimize: false,
    };

    const fileLoaderRule = config.module.rules.find(
      (rule) =>
        typeof rule === "object" &&
        rule !== null &&
        rule.test instanceof RegExp &&
        rule.test.test(".svg"),
    );
    if (fileLoaderRule && typeof fileLoaderRule === "object") {
      fileLoaderRule.exclude = /\.svg$/i;
    }
    config.module.rules.push(
      {
        test: /\.svg$/i,
        resourceQuery: /url/,
        type: "asset/resource",
      }
    );

    return config;
  },
};

export default nextConfig;