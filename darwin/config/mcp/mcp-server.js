#!/usr/bin/env node

/**
 * DARWIN MCP Server
 * Model Context Protocol bridge for Claude Desktop/VS Code
 *
 * Exposes DARWIN's conversation history and knowledge base as MCP tools
 */

const http = require('http');
const https = require('https');

// Configuration from environment variables
const DARWIN_API_URL = process.env.DARWIN_API_URL || 'http://localhost:8091';
const DARWIN_API_TOKEN = process.env.DARWIN_API_TOKEN || 'darwin_local_dev';
const DEBUG = process.env.DEBUG === 'true';
const LOG_LEVEL = process.env.LOG_LEVEL || 'info';

// MCP Protocol Version
const MCP_VERSION = '1.0.0';

/**
 * Logger utility
 */
function log(level, message, data = null) {
  if (LOG_LEVEL === 'debug' || (LOG_LEVEL === 'info' && level !== 'debug')) {
    const timestamp = new Date().toISOString();
    console.error(`[${timestamp}] [${level.toUpperCase()}] ${message}`);
    if (data && DEBUG) {
      console.error(JSON.stringify(data, null, 2));
    }
  }
}

/**
 * Make HTTP request to DARWIN API
 */
function makeRequest(endpoint, method = 'GET', body = null) {
  return new Promise((resolve, reject) => {
    const url = new URL(endpoint, DARWIN_API_URL);
    const isHttps = url.protocol === 'https:';
    const httpModule = isHttps ? https : http;

    const options = {
      hostname: url.hostname,
      port: url.port || (isHttps ? 443 : 80),
      path: url.pathname + url.search,
      method: method,
      headers: {
        'Content-Type': 'application/json',
        'User-Agent': 'DARWIN-MCP-Server/1.0.0',
      }
    };

    if (DARWIN_API_TOKEN) {
      options.headers['Authorization'] = `Bearer ${DARWIN_API_TOKEN}`;
    }

    if (body) {
      const bodyStr = JSON.stringify(body);
      options.headers['Content-Length'] = Buffer.byteLength(bodyStr);
    }

    log('debug', `Making request to ${url.toString()}`, { method, body });

    const req = httpModule.request(options, (res) => {
      let data = '';

      res.on('data', (chunk) => {
        data += chunk;
      });

      res.on('end', () => {
        try {
          const parsed = JSON.parse(data);
          log('debug', 'Response received', parsed);
          resolve(parsed);
        } catch (e) {
          log('error', 'Failed to parse response', { data, error: e.message });
          reject(new Error('Invalid JSON response'));
        }
      });
    });

    req.on('error', (error) => {
      log('error', 'Request failed', { error: error.message });
      reject(error);
    });

    if (body) {
      req.write(JSON.stringify(body));
    }

    req.end();
  });
}

/**
 * MCP Tool: darwin_search_context
 * Search conversations and knowledge base
 */
async function searchContext(params) {
  const { query, top_k = 5, domain = null, platforms = null, date_from = null, date_to = null } = params;

  log('info', `Searching context for: "${query}"`);

  const searchParams = new URLSearchParams({
    query,
    top_k: top_k.toString()
  });

  if (domain) searchParams.append('domain', domain);
  if (platforms) searchParams.append('platforms', platforms.join(','));
  if (date_from) searchParams.append('date_from', date_from);
  if (date_to) searchParams.append('date_to', date_to);

  const endpoint = `/api/v1/mcp/search?${searchParams.toString()}`;
  const result = await makeRequest(endpoint, 'GET');

  return {
    results: result.results || [],
    query: result.query || query,
    total_results: result.total_results || 0,
    message: `Found ${result.total_results || 0} relevant conversations`
  };
}

/**
 * MCP Tool: darwin_save_conversation
 * Save current conversation to DARWIN
 */
async function saveConversation(params) {
  const { title, domain = 'general', tags = [], messages = [] } = params;

  log('info', `Saving conversation: "${title}"`);

  const endpoint = '/api/v1/mcp/save';
  const result = await makeRequest(endpoint, 'POST', {
    title,
    domain,
    tags,
    messages,
    platform: 'claude-code',
    metadata: {
      saved_at: new Date().toISOString(),
      source: 'mcp-server'
    }
  });

  return {
    conversation_id: result.conversation_id,
    message: `Conversation saved successfully as ${result.conversation_id}`
  };
}

/**
 * MCP Tool: darwin_list_recent
 * List recent conversations
 */
async function listRecent(params) {
  const { limit = 10, domain = null } = params;

  log('info', `Listing ${limit} recent conversations`);

  const searchParams = new URLSearchParams({
    limit: limit.toString()
  });

  if (domain) searchParams.append('domain', domain);

  const endpoint = `/api/v1/mcp/recent?${searchParams.toString()}`;
  const result = await makeRequest(endpoint, 'GET');

  return {
    conversations: result.conversations || [],
    total: result.total || 0,
    message: `Retrieved ${result.total || 0} recent conversations`
  };
}

/**
 * MCP Protocol Handler
 */
async function handleMCPRequest(request) {
  const { tool, params = {} } = request;

  log('info', `Handling MCP tool call: ${tool}`);

  switch (tool) {
    case 'darwin_search_context':
      return await searchContext(params);

    case 'darwin_save_conversation':
      return await saveConversation(params);

    case 'darwin_list_recent':
      return await listRecent(params);

    default:
      throw new Error(`Unknown tool: ${tool}`);
  }
}

/**
 * MCP Server Main Loop
 * Reads JSON-RPC messages from stdin, writes responses to stdout
 */
async function main() {
  log('info', 'DARWIN MCP Server starting...');
  log('info', `API URL: ${DARWIN_API_URL}`);
  log('info', `MCP Protocol Version: ${MCP_VERSION}`);

  let buffer = '';

  process.stdin.on('data', async (chunk) => {
    buffer += chunk.toString();

    // Process complete JSON messages (newline-delimited)
    const lines = buffer.split('\n');
    buffer = lines.pop() || ''; // Keep incomplete line in buffer

    for (const line of lines) {
      if (!line.trim()) continue;

      try {
        const request = JSON.parse(line);
        log('debug', 'Received request', request);

        // Handle MCP protocol messages
        if (request.method === 'initialize') {
          // MCP initialization
          const response = {
            jsonrpc: '2.0',
            id: request.id,
            result: {
              protocolVersion: MCP_VERSION,
              capabilities: {
                tools: [
                  {
                    name: 'darwin_search_context',
                    description: 'Search DARWIN conversation history and knowledge base',
                    parameters: {
                      query: { type: 'string', required: true, description: 'Search query' },
                      top_k: { type: 'number', default: 5, description: 'Number of results' },
                      domain: { type: 'string', description: 'Filter by domain' },
                      platforms: { type: 'array', description: 'Filter by platforms' },
                      date_from: { type: 'string', description: 'Start date (YYYY-MM-DD)' },
                      date_to: { type: 'string', description: 'End date (YYYY-MM-DD)' }
                    }
                  },
                  {
                    name: 'darwin_save_conversation',
                    description: 'Save current conversation to DARWIN',
                    parameters: {
                      title: { type: 'string', required: true, description: 'Conversation title' },
                      domain: { type: 'string', default: 'general', description: 'Domain category' },
                      tags: { type: 'array', description: 'Tags for categorization' },
                      messages: { type: 'array', description: 'Conversation messages' }
                    }
                  },
                  {
                    name: 'darwin_list_recent',
                    description: 'List recent conversations from DARWIN',
                    parameters: {
                      limit: { type: 'number', default: 10, description: 'Number of conversations' },
                      domain: { type: 'string', description: 'Filter by domain' }
                    }
                  }
                ]
              },
              serverInfo: {
                name: 'DARWIN Meta-Research Brain',
                version: '1.0.0'
              }
            }
          };
          process.stdout.write(JSON.stringify(response) + '\n');
        } else if (request.method === 'tools/call') {
          // Tool invocation
          try {
            const result = await handleMCPRequest({
              tool: request.params.name,
              params: request.params.arguments || {}
            });

            const response = {
              jsonrpc: '2.0',
              id: request.id,
              result: {
                content: [
                  {
                    type: 'text',
                    text: JSON.stringify(result, null, 2)
                  }
                ]
              }
            };
            process.stdout.write(JSON.stringify(response) + '\n');
          } catch (error) {
            const errorResponse = {
              jsonrpc: '2.0',
              id: request.id,
              error: {
                code: -32603,
                message: error.message
              }
            };
            process.stdout.write(JSON.stringify(errorResponse) + '\n');
          }
        }
      } catch (error) {
        log('error', 'Failed to process request', { error: error.message, line });
      }
    }
  });

  process.stdin.on('end', () => {
    log('info', 'DARWIN MCP Server stopping...');
    process.exit(0);
  });

  // Handle process signals
  process.on('SIGINT', () => {
    log('info', 'Received SIGINT, shutting down...');
    process.exit(0);
  });

  process.on('SIGTERM', () => {
    log('info', 'Received SIGTERM, shutting down...');
    process.exit(0);
  });

  log('info', 'DARWIN MCP Server ready');
}

// Start the server
main().catch((error) => {
  log('error', 'Fatal error', { error: error.message });
  process.exit(1);
});
