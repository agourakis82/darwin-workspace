#!/usr/bin/env node

import { Server } from '@modelcontextprotocol/sdk/server/index.js';
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';
import {
  CallToolRequestSchema,
  ListToolsRequestSchema,
} from '@modelcontextprotocol/sdk/types.js';
import axios from 'axios';

const DARWIN_WEB_API = process.env.DARWIN_WEB_API || 'https://api.agourakis.med.br';

class DarwinWebClientMCP {
  private server: Server;

  constructor() {
    this.server = new Server(
      {
        name: 'darwin-web-client',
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
      console.error('[MCP Web Client Error]', error);
    };

    process.on('SIGINT', async () => {
      await this.server.close();
      process.exit(0);
    });
  }

  private setupToolHandlers(): void {
    // List available tools by fetching from web API
    this.server.setRequestHandler(ListToolsRequestSchema, async () => {
      try {
        const response = await axios.get(`${DARWIN_WEB_API}/tools`, { timeout: 5000 });
        return response.data;
      } catch (error) {
        console.error('Failed to fetch tools from web API:', error);
        return { tools: [] };
      }
    });

    // Handle tool calls by proxying to web API
    this.server.setRequestHandler(CallToolRequestSchema, async (request) => {
      const { name, arguments: args } = request.params;

      try {
        const response = await axios.post(
          `${DARWIN_WEB_API}/execute/${name}`,
          args || {},
          {
            timeout: 60000,
            headers: {
              'Content-Type': 'application/json',
            },
          }
        );

        return {
          content: [
            {
              type: 'text',
              text: JSON.stringify(response.data, null, 2),
            },
          ],
        };
      } catch (error) {
        const errorMessage = error instanceof Error ? error.message : 'Unknown error';
        return {
          content: [
            {
              type: 'text',
              text: `Error executing ${name} via web API: ${errorMessage}`,
            },
          ],
        };
      }
    });
  }

  async run(): Promise<void> {
    const transport = new StdioServerTransport();
    await this.server.connect(transport);
    console.error(`Darwin Web Client MCP running, connected to ${DARWIN_WEB_API}`);
  }
}

const client = new DarwinWebClientMCP();
client.run().catch(console.error);