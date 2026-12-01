#!/usr/bin/env node
const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs');

const WORKSPACE_DIR = path.resolve(__dirname, '..');

// Log to the project logs directory
const logDir = path.join(WORKSPACE_DIR, 'logs');
if (!fs.existsSync(logDir)) {
  try {
    fs.mkdirSync(logDir, { recursive: true });
  } catch (e) {}
}
const logFile = path.join(logDir, 'dock_mcp.log');

function log(msg) {
  try {
    fs.appendFileSync(logFile, `[${new Date().toISOString()}] ${msg}\n`);
  } catch (e) {}
}

let buffer = '';
process.stdin.on('data', (chunk) => {
  buffer += chunk.toString('utf8');
  let lineEnd;
  while ((lineEnd = buffer.indexOf('\n')) !== -1) {
    const line = buffer.slice(0, lineEnd).trim();
    buffer = buffer.slice(lineEnd + 1);
    if (line) {
      handleMessage(line);
    }
  }
});

function send(msg) {
  const str = JSON.stringify(msg) + '\n';
  process.stdout.write(str);
}

function handleMessage(line) {
  log(`Received: ${line}`);
  let req;
  try {
    req = JSON.parse(line);
  } catch (err) {
    log(`Failed to parse message: ${err}`);
    return;
  }

  if (req.method === 'initialize') {
    send({
      jsonrpc: '2.0',
      id: req.id,
      result: {
        protocolVersion: '2024-11-05',
        capabilities: {
          tools: {}
        },
        serverInfo: {
          name: 'dock-mcp',
          version: '1.0.0'
        }
      }
    });
  } else if (req.method === 'initialized') {
    // No response needed
  } else if (req.method === 'tools/list') {
    send({
      jsonrpc: '2.0',
      id: req.id,
      result: {
        tools: [
          {
            name: 'run_dock',
            description: 'Run a dock command in the workspace. Limited strictly to the current workspace.',
            inputSchema: {
              type: 'object',
              properties: {
                subcommand: {
                  type: 'string',
                  description: 'The dock subcommand to run (e.g. install, update, test, coverage, restart, shell, uninstall, env, pip)'
                },
                args: {
                  type: 'array',
                  items: {
                    type: 'string'
                  },
                  description: 'Arguments to pass to the dock command'
                }
              },
              required: ['subcommand']
            }
          }
        ]
      }
    });
  } else if (req.method === 'tools/call') {
    const toolName = req.params.name;
    if (toolName === 'run_dock') {
      const subcommand = req.params.arguments.subcommand;
      const cmdArgs = req.params.arguments.args || [];
      
      log(`Calling run_dock: ${subcommand} ${cmdArgs.join(' ')}`);
      
      // Execute the dock script
      const dockPath = path.join(WORKSPACE_DIR, 'dock');
      const child = spawn(dockPath, [subcommand, ...cmdArgs], {
        cwd: WORKSPACE_DIR,
        env: { ...process.env, TTY: '' } // Ensure non-interactive
      });
      
      let stdout = '';
      let stderr = '';
      
      child.stdout.on('data', (data) => {
        stdout += data.toString();
      });
      
      child.stderr.on('data', (data) => {
        stderr += data.toString();
      });
      
      child.on('close', (code) => {
        log(`Command closed with code ${code}`);
        send({
          jsonrpc: '2.0',
          id: req.id,
          result: {
            content: [
              {
                type: 'text',
                text: `Exit Code: ${code}\n\nSTDOUT:\n${stdout}\n\nSTDERR:\n${stderr}`
              }
            ],
            isError: code !== 0
          }
        });
      });
      
      child.on('error', (err) => {
        log(`Spawn error: ${err}`);
        send({
          jsonrpc: '2.0',
          id: req.id,
          result: {
            content: [
              {
                type: 'text',
                text: `Failed to execute: ${err.message}`
              }
            ],
            isError: true
          }
        });
      });
    } else {
      send({
        jsonrpc: '2.0',
        id: req.id,
        error: {
          code: -32601,
          message: `Method not found: ${toolName}`
        }
      });
    }
  } else {
    if (req.id !== undefined) {
      send({
        jsonrpc: '2.0',
        id: req.id,
        error: {
          code: -32601,
          message: `Method not found: ${req.method}`
        }
      });
    }
  }
}
