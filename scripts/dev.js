const { spawn, execSync } = require('node:child_process');
const fs = require('node:fs');
const path = require('node:path');

const rootDir = path.resolve(__dirname, '..');
const backendDir = path.join(rootDir, 'backend');
const frontendDir = path.join(rootDir, 'frontend');

function resolvePython() {
  const winVenv = path.join(backendDir, 'venv', 'Scripts', 'python.exe');
  if (fs.existsSync(winVenv)) {
    return winVenv;
  }
  const posixVenv = path.join(backendDir, 'venv', 'bin', 'python');
  if (fs.existsSync(posixVenv)) {
    return posixVenv;
  }
  return 'python';
}

function prefixStream(stream, label) {
  let buffer = '';
  stream.on('data', (chunk) => {
    buffer += chunk.toString();
    const lines = buffer.split(/\r?\n/);
    buffer = lines.pop() ?? '';
    for (const line of lines) {
      if (line.length > 0) {
        process.stdout.write(`[${label}] ${line}\n`);
      }
    }
  });
  stream.on('end', () => {
    if (buffer.length > 0) {
      process.stdout.write(`[${label}] ${buffer}\n`);
    }
  });
}

function killTree(child) {
  if (!child || child.killed || !child.pid) {
    return;
  }
  if (process.platform === 'win32') {
    try {
      execSync(`taskkill /pid ${child.pid} /T /F`, { stdio: 'ignore' });
    } catch {
      // Process already exited.
    }
  } else {
    child.kill('SIGTERM');
  }
}

const pythonBin = resolvePython();
console.log(`Starting BrocAi Backend (http://127.0.0.1:8000) using ${pythonBin}...`);
console.log('Starting BrocAi Frontend (http://localhost:4200)...');

const backend = spawn(pythonBin, ['manage.py', 'runserver', '127.0.0.1:8000'], {
  cwd: backendDir,
  stdio: ['ignore', 'pipe', 'pipe'],
});

const frontend =
  process.platform === 'win32'
    ? spawn(process.env.ComSpec || 'cmd.exe', ['/d', '/s', '/c', 'npm start'], {
        cwd: frontendDir,
        stdio: ['ignore', 'pipe', 'pipe'],
      })
    : spawn('npm', ['start'], {
        cwd: frontendDir,
        stdio: ['ignore', 'pipe', 'pipe'],
      });

prefixStream(backend.stdout, 'backend');
prefixStream(backend.stderr, 'backend');
prefixStream(frontend.stdout, 'frontend');
prefixStream(frontend.stderr, 'frontend');

let shuttingDown = false;
function shutdown(code = 0) {
  if (shuttingDown) {
    return;
  }
  shuttingDown = true;
  killTree(backend);
  killTree(frontend);
  process.exit(code);
}

process.on('SIGINT', () => shutdown(0));
process.on('SIGTERM', () => shutdown(0));

backend.on('exit', (code) => {
  if (!shuttingDown) {
    console.error(`[backend] exited with code ${code ?? 0}`);
    shutdown(code ?? 1);
  }
});

frontend.on('exit', (code) => {
  if (!shuttingDown) {
    console.error(`[frontend] exited with code ${code ?? 0}`);
    shutdown(code ?? 1);
  }
});
