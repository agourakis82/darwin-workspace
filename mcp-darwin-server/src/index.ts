#!/usr/bin/env node

import { Server } from '@modelcontextprotocol/sdk/server/index.js';
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';
import {
  CallToolRequestSchema,
  ListToolsRequestSchema,
  Tool,
} from '@modelcontextprotocol/sdk/types.js';
import axios from 'axios';

// Darwin API configuration
const DARWIN_API_BASE = process.env.DARWIN_API_BASE || 'http://localhost:8090';
const OLLAMA_API_BASE = process.env.OLLAMA_API_BASE || 'http://localhost:11434';

class DarwinMCPServer {
  private server: Server;

  constructor() {
    this.server = new Server(
      {
        name: 'darwin-ai-server',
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

  private setupErrorHandling(): void {
    this.server.onerror = (error) => {
      console.error('[MCP Error]', error);
    };

    process.on('SIGINT', async () => {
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
            description: 'Query the local Ollama AI model with a prompt',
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
            name: 'darwin_list_models',
            description: 'List available AI models in the local Ollama instance',
            inputSchema: {
              type: 'object',
              properties: {},
            },
          },
          {
            name: 'darwin_research_biomaterials',
            description: 'Use Darwin for biomaterials research queries',
            inputSchema: {
              type: 'object',
              properties: {
                query: {
                  type: 'string',
                  description: 'Research question about biomaterials, tissue engineering, or medical devices',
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

          case 'darwin_list_models':
            return await this.listModels();

          case 'darwin_research_biomaterials':
            return await this.researchBiomaterials((args as any)?.query || '');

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
      const ollamaHealth = await axios.get(OLLAMA_API_BASE + '/api/tags', { timeout: 5000 });

      const status = {
        ollama: ollamaHealth.status === 200 ? 'healthy' : 'unhealthy',
        timestamp: new Date().toISOString(),
        models_available: ollamaHealth.data.models?.length || 0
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

  private async queryAI(prompt: string, model: string = 'llama3.2:3b') {
    try {
      const response = await axios.post(OLLAMA_API_BASE + '/api/generate', {
        model,
        prompt,
        stream: false,
      }, { timeout: 60000 });

      return {
        content: [
          {
            type: 'text',
            text: 'AI Response (Model: ' + model + '):\n\n' + response.data.response,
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

  private async listModels() {
    try {
      const response = await axios.get(OLLAMA_API_BASE + '/api/tags');
      const models = response.data.models || [];

      const modelList = models.map((model: any) =>
        '- ' + model.name + ' (Size: ' + (model.size / 1024 / 1024 / 1024).toFixed(1) + 'GB)'
      ).join('\n');

      return {
        content: [
          {
            type: 'text',
            text: 'Available AI Models:\n' + modelList,
          },
        ],
      };
    } catch (error) {
      return {
        content: [
          {
            type: 'text',
            text: 'Failed to list models: ' + (error instanceof Error ? error.message : 'Unknown error'),
          },
        ],
      };
    }
  }

  private async researchBiomaterials(query: string) {
    try {
      const prompt = `As a biomaterials research specialist, please analyze this query and provide detailed scientific insights: ${query}

Please consider:
- Material properties and biocompatibility
- Manufacturing processes and scalability
- Clinical applications and regulatory considerations
- Recent advances and future directions
- Potential challenges and solutions`;

      const response = await axios.post(OLLAMA_API_BASE + '/api/generate', {
        model: 'llama3.2:3b',
        prompt,
        stream: false,
      }, { timeout: 60000 });

      return {
        content: [
          {
            type: 'text',
            text: 'Darwin Biomaterials Research Analysis:\n\n' + response.data.response,
          },
        ],
      };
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

      const response = await axios.post(OLLAMA_API_BASE + '/api/generate', {
        model: 'llama3.2:3b',
        prompt,
        stream: false,
      }, { timeout: 60000 });

      return {
        content: [
          {
            type: 'text',
            text: 'Darwin Literature Research Analysis:\n\n' + response.data.response,
          },
        ],
      };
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
      const payload = {
        content: (args?.content as string) || '',
        info: (args?.content as string) || '',
        title: (args?.title as string) || undefined,
        platform: (args?.platform as string) || 'chatgpt',
        domain: (args?.domain as string) || 'general',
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
    const transport = new StdioServerTransport();
    await this.server.connect(transport);
    console.error('Darwin MCP Server running on stdio');
  }
}

const server = new DarwinMCPServer();
server.run().catch(console.error);
