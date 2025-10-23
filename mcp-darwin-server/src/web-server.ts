#!/usr/bin/env node

import express from 'express';
import cors from 'cors';
import { Server } from '@modelcontextprotocol/sdk/server/index.js';
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';
import {
  CallToolRequestSchema,
  ListToolsRequestSchema,
} from '@modelcontextprotocol/sdk/types.js';
import axios from 'axios';
import WebSocket from 'ws';
import { readFileSync } from 'fs';
import { fileURLToPath } from 'url';
import { dirname, join } from 'path';

// Configuration
const PORT = Number(process.env.PORT || 3333);
const HOST = process.env.HOST || '127.0.0.1';
const DARWIN_API_BASE = process.env.DARWIN_API_BASE || 'https://api.agourakis.med.br';
const OLLAMA_API_BASE = process.env.OLLAMA_API_BASE || 'https://api.agourakis.med.br';
const PUBLIC_BASE_URL = process.env.PUBLIC_BASE_URL || `http://localhost:${PORT}`;

class DarwinWebMCPServer {
  private server: Server;
  private app: express.Application;

  constructor() {
    this.app = express();
    this.setupExpress();

    this.server = new Server(
      {
        name: 'darwin-web-server',
        version: '1.0.0',
      },
      {
        capabilities: {
          tools: {},
        },
      }
    );

    this.setupToolHandlers();
    this.setupErrorHandling();
  }

  private setupExpress(): void {
    // Enable CORS for all routes
    this.app.use(cors({
      origin: '*',
      methods: ['GET', 'POST', 'OPTIONS'],
      allowedHeaders: ['Content-Type', 'Authorization'],
    }));

    this.app.use(express.json());
    this.app.use((req, _res, next) => {
      console.log(`[MCP] ${req.method} ${req.originalUrl}`);
      next();
    });

    this.app.get('/.well-known/mcp.json', (_req, res) => {
      res.json({
        mcp: '1.0',
        name: 'Darwin MCP Server',
        version: '1.0.0',
        description: 'MCP tools for Darwin AI platform integration',
        servers: [
          {
            url: PUBLIC_BASE_URL,
            transport: 'https',
            capabilities: {
              listTools: true,
              callTool: true,
            },
          },
        ],
      });
    });

    // OpenAPI schema for Custom GPT Actions
    this.app.get('/.well-known/openapi.json', (_req, res) => {
      try {
        const __filename = fileURLToPath(import.meta.url);
        const __dirname = dirname(__filename);
        const schemaPath = join(__dirname, '..', 'config', 'openapi-schema.json');
        const schema = JSON.parse(readFileSync(schemaPath, 'utf8'));
        res.json(schema);
      } catch (error) {
        console.error('[MCP] Failed to load OpenAPI schema:', error);
        res.status(500).json({ error: 'Failed to load OpenAPI schema' });
      }
    });

    // Health check endpoint
    this.app.get('/health', (req, res) => {
      res.json({
        status: 'healthy',
        service: 'darwin-mcp-server',
        timestamp: new Date().toISOString()
      });
    });

    // MCP tools endpoint
    this.app.get('/tools', (req, res) => {
      res.json({
        tools: [
          {
            name: 'darwin_health_check',
            description: 'Check if Darwin AI platform is running and healthy',
            inputSchema: {
              type: 'object',
              properties: {},
            },
          },
          {
            name: 'darwin_query_ai',
            description: 'Query the Darwin AI platform with a prompt',
            inputSchema: {
              type: 'object',
              properties: {
                prompt: {
                  type: 'string',
                  description: 'The question or prompt for the AI model',
                },
                model: {
                  type: 'string',
                  description: 'AI model to use (default: llama3.2:3b)',
                  default: 'llama3.2:3b',
                },
              },
              required: ['prompt'],
            },
          },
          {
            name: 'darwin_research_multidisciplinary',
            description: 'Multidisciplinary research queries: PBPK modeling, pharmacokinetics, drug discovery, AI/ML in medicine, computational pharmacology, or any scientific domain',
            inputSchema: {
              type: 'object',
              properties: {
                query: {
                  type: 'string',
                  description: 'Research question in any scientific domain (pharmacology, AI/ML, computational methods, drug design, etc.)',
                },
              },
              required: ['query'],
            },
          },
          {
            name: 'darwin_research_literature',
            description: 'Search and analyze scientific literature',
            inputSchema: {
              type: 'object',
              properties: {
                topic: {
                  type: 'string',
                  description: 'Scientific topic to research',
                },
              },
              required: ['topic'],
            },
          },
          {
            name: 'darwin_save_memory',
            description: 'Store contextual memory into DARWIN semantic memory (ChromaDB)',
            inputSchema: {
              type: 'object',
              properties: {
                content: {
                  type: 'string',
                  description: 'Raw text content to persist',
                },
                title: {
                  type: 'string',
                  description: 'Optional descriptive title',
                },
                platform: {
                  type: 'string',
                  description: 'Source platform (chatgpt, claude, etc)',
                  default: 'chatgpt',
                },
                domain: {
                  type: 'string',
                  description: 'Knowledge domain (biomaterials, general, etc)',
                  default: 'general',
                },
                tags: {
                  type: 'array',
                  items: {
                    type: 'string',
                  },
                  description: 'Optional list of tags',
                },
              },
              required: ['content'],
            },
          },
          {
            name: 'darwin_search_memory',
            description: 'Retrieve related memories from DARWIN semantic memory',
            inputSchema: {
              type: 'object',
              properties: {
                query: {
                  type: 'string',
                  description: 'Free-text query to match against stored memories',
                },
                top_k: {
                  type: 'integer',
                  description: 'Number of results to return',
                  default: 5,
                },
                domain: {
                  type: 'string',
                  description: 'Optional domain filter',
                },
                platform: {
                  type: 'string',
                  description: 'Optional platform filter',
                },
                tags: {
                  type: 'array',
                  items: {
                    type: 'string',
                  },
                  description: 'Only return memories that include at least one tag',
                },
              },
              required: ['query'],
            },
          },
        ],
      });
    });

    // Execute tool endpoint
    this.app.post('/execute/:toolName', async (req, res) => {
      const { toolName } = req.params;
      const args = req.body;

      try {
        let result;
        switch (toolName) {
          case 'darwin_health_check':
            result = await this.healthCheck();
            break;
          case 'darwin_query_ai':
            result = await this.queryAI(args.prompt, args.model);
            break;
          case 'darwin_research_multidisciplinary':
            result = await this.researchMultidisciplinary(args.query, args.domain);
            break;
          case 'darwin_research_literature':
            result = await this.researchLiterature(args.topic);
            break;
          case 'darwin_save_memory':
            result = await this.saveMemory(args);
            break;
          case 'darwin_search_memory':
            result = await this.searchMemory(args);
            break;
          default:
            return res.status(400).json({ error: 'Unknown tool: ' + toolName });
        }
        res.json(result);
      } catch (error) {
        const errorMessage = error instanceof Error ? error.message : 'Unknown error';
        res.status(500).json({
          error: 'Tool execution failed: ' + errorMessage
        });
      }
    });

    // Serve static info page
    this.app.get('/', (req, res) => {
      res.json({
        service: 'Darwin MCP Server',
        version: '1.0.0',
        endpoints: {
          health: '/health',
          tools: '/tools',
          execute: '/execute/:toolName'
        },
        domains: {
          api: 'https://api.agourakis.med.br',
          frontend: 'https://darwin.agourakis.med.br'
        }
      });
    });
  }

  private setupErrorHandling(): void {
    this.server.onerror = (error) => {
      console.error('[MCP Error]', error);
    };

    process.on('SIGINT', async () => {
      console.log('Shutting down Darwin MCP Server...');
      await this.server.close();
      process.exit(0);
    });
  }

  private setupToolHandlers(): void {
    // List available tools
    this.server.setRequestHandler(ListToolsRequestSchema, async () => {
      return {
        tools: [
          {
            name: 'darwin_health_check',
            description: 'Check if Darwin AI platform is running and healthy',
            inputSchema: {
              type: 'object',
              properties: {},
            },
          },
          {
            name: 'darwin_query_ai',
            description: 'Query the Darwin AI platform with a prompt',
            inputSchema: {
              type: 'object',
              properties: {
                prompt: {
                  type: 'string',
                  description: 'The question or prompt for the AI model',
                },
                model: {
                  type: 'string',
                  description: 'AI model to use (default: llama3.2:3b)',
                  default: 'llama3.2:3b',
                },
              },
              required: ['prompt'],
            },
          },
          {
            name: 'darwin_research_multidisciplinary',
            description: 'Multidisciplinary research queries: PBPK modeling, pharmacokinetics, drug discovery, AI/ML in medicine, computational pharmacology, or any scientific domain',
            inputSchema: {
              type: 'object',
              properties: {
                query: {
                  type: 'string',
                  description: 'Research question in any scientific domain (pharmacology, AI/ML, computational methods, drug design, etc.)',
                },
              },
              required: ['query'],
            },
          },
          {
            name: 'darwin_research_literature',
            description: 'Search and analyze scientific literature',
            inputSchema: {
              type: 'object',
              properties: {
                topic: {
                  type: 'string',
                  description: 'Scientific topic to research',
                },
              },
              required: ['topic'],
            },
          },
          {
            name: 'darwin_save_memory',
            description: 'Store contextual memory into DARWIN semantic memory (ChromaDB)',
            inputSchema: {
              type: 'object',
              properties: {
                content: {
                  type: 'string',
                  description: 'Raw text content to persist',
                },
                title: {
                  type: 'string',
                  description: 'Optional descriptive title',
                },
                platform: {
                  type: 'string',
                  description: 'Source platform (chatgpt, claude, etc)',
                  default: 'chatgpt',
                },
                domain: {
                  type: 'string',
                  description: 'Knowledge domain (biomaterials, general, etc)',
                  default: 'general',
                },
                tags: {
                  type: 'array',
                  items: {
                    type: 'string',
                  },
                  description: 'Optional list of tags',
                },
              },
              required: ['content'],
            },
          },
          {
            name: 'darwin_search_memory',
            description: 'Retrieve related memories from DARWIN semantic memory',
            inputSchema: {
              type: 'object',
              properties: {
                query: {
                  type: 'string',
                  description: 'Free-text query to match against stored memories',
                },
                top_k: {
                  type: 'integer',
                  description: 'Number of results to return',
                  default: 5,
                },
                domain: {
                  type: 'string',
                  description: 'Optional domain filter',
                },
                platform: {
                  type: 'string',
                  description: 'Optional platform filter',
                },
                tags: {
                  type: 'array',
                  items: {
                    type: 'string',
                  },
                  description: 'Only return memories that include at least one tag',
                },
              },
              required: ['query'],
            },
          },
        ],
      };
    });

    // Handle tool calls
    this.server.setRequestHandler(CallToolRequestSchema, async (request) => {
      const { name, arguments: args } = request.params;

      try {
        switch (name) {
          case 'darwin_health_check':
            return await this.healthCheck();

          case 'darwin_query_ai':
            return await this.queryAI(
              (args as any)?.prompt || '',
              (args as any)?.model || 'llama3.2:3b'
            );

          case 'darwin_research_multidisciplinary':
            return await this.researchMultidisciplinary((args as any)?.query || '', (args as any)?.domain);

          case 'darwin_research_literature':
            return await this.researchLiterature((args as any)?.topic || '');

          case 'darwin_save_memory':
            return await this.saveMemory(args as Record<string, unknown>);

          case 'darwin_search_memory':
            return await this.searchMemory(args as Record<string, unknown>);

          default:
            throw new Error('Unknown tool: ' + name);
        }
      } catch (error) {
        const errorMessage = error instanceof Error ? error.message : 'Unknown error';
        return {
          content: [
            {
              type: 'text',
              text: 'Error executing ' + name + ': ' + errorMessage,
            },
          ],
        };
      }
    });
  }

  private async healthCheck() {
    try {
      // Check if running locally or remotely
      const isLocal = OLLAMA_API_BASE.includes('localhost');
      const ollamaUrl = isLocal ? 'http://localhost:11434/api/tags' : OLLAMA_API_BASE + '/api/tags';

      const ollamaHealth = await axios.get(ollamaUrl, {
        timeout: 5000,
        headers: {
          'Accept': 'application/json'
        }
      });

      const status = {
        ollama: ollamaHealth.status === 200 ? 'healthy' : 'unhealthy',
        timestamp: new Date().toISOString(),
        models_available: ollamaHealth.data.models?.length || 0,
        environment: isLocal ? 'local' : 'remote',
        api_base: DARWIN_API_BASE,
      };

      return {
        content: [
          {
            type: 'text',
            text: 'Darwin Platform Health Check:\n' + JSON.stringify(status, null, 2),
          },
        ],
      };
    } catch (error) {
      return {
        content: [
          {
            type: 'text',
            text: 'Health check failed: ' + (error instanceof Error ? error.message : 'Unknown error'),
          },
        ],
      };
    }
  }

  private async queryAI(prompt: string, model: string = 'llama3.1:8b-instruct-q4_0') {
    try {
      const ollamaUrl = 'http://localhost:11434/api/generate';

      const response = await axios.post(ollamaUrl, {
        model,
        prompt,
        stream: false,
      }, {
        timeout: 60000,
        headers: {
          'Content-Type': 'application/json'
        }
      });

      return {
        content: [
          {
            type: 'text',
            text: 'Darwin AI Response (Model: ' + model + '):\n\n' + response.data.response,
          },
        ],
      };
    } catch (error) {
      return {
        content: [
          {
            type: 'text',
            text: 'AI query failed: ' + (error instanceof Error ? error.message : 'Unknown error'),
          },
        ],
      };
    }
  }

  private async researchMultidisciplinary(query: string, domain?: string) {
    try {
      const domainContext = domain 
        ? `Focus on the ${domain} domain.` 
        : 'Approach this from a multidisciplinary perspective integrating relevant fields (PBPK modeling, pharmacology, AI/ML, computational methods, neuroscience, etc.).';
      
      const prompt = `As a multidisciplinary scientific research specialist, analyze this query with rigorous technical depth: ${query}

${domainContext}

Provide comprehensive insights considering:
- Theoretical foundations and mechanistic understanding
- Quantitative methods and computational approaches
- Current state of the art and recent advances (2023-2025)
- Methodological limitations and epistemic boundaries
- Cross-disciplinary integration opportunities
- Future research directions and unresolved questions

Maintain Q1/Nature-level scientific rigor with appropriate technical terminology.`;

      return await this.queryAI(prompt, 'darwin-biomaterials-local:latest');
    } catch (error) {
      return {
        content: [
          {
            type: 'text',
            text: 'Biomaterials research failed: ' + (error instanceof Error ? error.message : 'Unknown error'),
          },
        ],
      };
    }
  }

  private async researchLiterature(topic: string) {
    try {
      const prompt = `As a scientific literature research assistant, please provide a comprehensive overview of the topic: ${topic}

Please include:
- Key research areas and current state of the field
- Major recent publications and findings
- Leading researchers and institutions
- Emerging trends and future research directions
- Potential gaps in current knowledge
- Methodological approaches commonly used`;

      return await this.queryAI(prompt, 'llama3.1:8b-instruct-q4_0');
    } catch (error) {
      return {
        content: [
          {
            type: 'text',
            text: 'Literature research failed: ' + (error instanceof Error ? error.message : 'Unknown error'),
          },
        ],
      };
    }
  }

  private async saveMemory(args: Record<string, unknown>) {
    try {
      // Valid domains from backend enum
      const validDomains = [
        'biomaterials', 'chemistry', 'pbpk', 'psychiatry', 'internal_medicine',
        'meta_discovery', 'q1_scholar', 'discovery', 'heliobiology', 'complex_systems',
        'physics', 'neuroscience', 'quantum', 'philosophy', 'code_generation', 'research', 'general'
      ];
      
      const requestedDomain = (args?.domain as string) || 'general';
      const domain = validDomains.includes(requestedDomain) ? requestedDomain : 'general';
      
      const payload = {
        content: (args?.content as string) || '',
        info: (args?.content as string) || '',
        title: (args?.title as string) || undefined,
        platform: (args?.platform as string) || 'chatgpt',
        domain: domain,
        tags: Array.isArray(args?.tags) ? (args?.tags as string[]) : undefined,
      };

      if (!payload.content) {
        throw new Error('Missing required field: content');
      }

      const response = await axios.post(
        DARWIN_API_BASE + '/api/v1/memory/save',
        payload,
        { timeout: 15000 }
      );

      return {
        content: [
          {
            type: 'text',
            text:
              'Memory stored successfully:\n' +
              JSON.stringify(response.data, null, 2),
          },
        ],
      };
    } catch (error) {
      return {
        content: [
          {
            type: 'text',
            text:
              'Failed to save memory: ' +
              (error instanceof Error ? error.message : 'Unknown error'),
          },
        ],
      };
    }
  }

  private async searchMemory(args: Record<string, unknown>) {
    try {
      const payload = {
        query: (args?.query as string) || '',
        top_k: (args?.top_k as number) || 5,
        domain: (args?.domain as string) || undefined,
        platform: (args?.platform as string) || undefined,
        tags: Array.isArray(args?.tags) ? (args?.tags as string[]) : undefined,
      };

      if (!payload.query) {
        throw new Error('Missing required field: query');
      }

      const response = await axios.post(
        DARWIN_API_BASE + '/api/v1/memory/search',
        payload,
        { timeout: 15000 }
      );

      const results = response.data?.results || [];
      const formatted =
        results.length === 0
          ? 'No related memories found.'
          : results
              .map(
                (item: any, index: number) =>
                  `${index + 1}. [${item.domain}] ${item.title} (score ${
                    item.score?.toFixed?.(3) ?? item.score
                  })\n${item.content}`
              )
              .join('\n\n');

      return {
        content: [
          {
            type: 'text',
            text: `Semantic memory results for "${payload.query}":\n\n${formatted}`,
          },
        ],
      };
    } catch (error) {
      return {
        content: [
          {
            type: 'text',
            text:
              'Failed to search memory: ' +
              (error instanceof Error ? error.message : 'Unknown error'),
          },
        ],
      };
    }
  }

  async run(): Promise<void> {
    // Start HTTP server
        this.app.listen(PORT, HOST, () => {
            console.log(`Darwin MCP Web Server running on ${HOST}:${PORT}`);
            console.log(`Health check: http://${HOST}:${PORT}/health`);
            console.log(`Tools: http://${HOST}:${PORT}/tools`);
    });

    console.log('Darwin MCP Web Server fully initialized');
  }
}

const server = new DarwinWebMCPServer();
server.run().catch(console.error);
