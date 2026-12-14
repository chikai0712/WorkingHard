#!/usr/bin/env node
/**
 * Cross-platform command runner for AI Video Studio (Windows PowerShell/CMD + macOS + Linux).
 * Eliminates hardcoded `.venv/bin/python`, `.venv-mlx/bin/python`, and `bash` commands in package.json.
 *
 * Usage:
 *   node scripts/run.mjs py <script.py> [args...]        # Runs with .venv Python + UTF-8
 *   node scripts/run.mjs py-mlx <script.py> [args...]    # Uses .venv-mlx on macOS, .venv on Windows
 *   node scripts/run.mjs tts <episode.json> [args...]    # Auto-picks Edge Neural TTS on Windows, Qwen MLX on macOS
 *   node scripts/run.mjs tunnel                          # Launches Cloudflare Tunnel bot (.ps1 on Win, .sh on Mac)
 *   node scripts/run.mjs win <script.ps1> [args...]      # Runs a Windows PowerShell script in scripts/windows/
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';

const isWin = process.platform === 'win32';
const projectRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');

const env = {
  ...process.env,
  PYTHONUTF8: '1',
  PYTHONIOENCODING: 'utf-8',
};

function firstExisting(candidates) {
  for (const p of candidates) {
    if (fs.existsSync(p)) return p;
  }
  return null;
}

function resolvePython(preferMlx = false) {
  if (isWin) {
    return (
      firstExisting([
        path.join(projectRoot, '.venv', 'Scripts', 'python.exe'),
        path.join(projectRoot, '.venv-win', 'Scripts', 'python.exe'),
      ]) || 'python'
    );
  }
  const macOrder = preferMlx
    ? [
        path.join(projectRoot, '.venv-mlx', 'bin', 'python'),
        path.join(projectRoot, '.venv', 'bin', 'python'),
      ]
    : [
        path.join(projectRoot, '.venv', 'bin', 'python'),
        path.join(projectRoot, '.venv-mlx', 'bin', 'python'),
      ];
  return firstExisting(macOrder) || 'python3';
}

function execOrExit(cmd, args) {
  const res = spawnSync(cmd, args, {
    cwd: projectRoot,
    stdio: 'inherit',
    env,
    windowsHide: false,
  });
  if (res.error) {
    console.error(`❌ 執行指令失敗 (${cmd}): ${res.error.message}`);
    process.exit(1);
  }
  process.exit(res.status ?? 0);
}

const [, , mode, ...rest] = process.argv;

if (!mode) {
  console.error('Usage: node scripts/run.mjs <py|py-mlx|tts|tunnel|win> [args...]');
  process.exit(1);
}

if (mode === 'py') {
  execOrExit(resolvePython(false), rest);
} else if (mode === 'py-mlx') {
  execOrExit(resolvePython(true), rest);
} else if (mode === 'tts') {
  const [episodeJson, ...extraArgs] = rest;
  if (!episodeJson) {
    console.error('Usage: node scripts/run.mjs tts <episodes/.../episode.json> [--only S05C]');
    process.exit(1);
  }
  const mlxPy = path.join(projectRoot, '.venv-mlx', 'bin', 'python');
  const useMacMlx = process.platform === 'darwin' && fs.existsSync(mlxPy);
  if (useMacMlx) {
    execOrExit(mlxPy, [
      'scripts/generate-qwen-tts.py',
      episodeJson,
      '--mode',
      'voice_clone',
      '--ref-audio',
      'public/voices/anchor.wav',
      '--tempo',
      '1.08',
      ...extraArgs,
    ]);
  } else {
    execOrExit(resolvePython(false), ['scripts/generate-tts-windows.py', episodeJson, ...extraArgs]);
  }
} else if (mode === 'tunnel') {
  if (isWin) {
    execOrExit('powershell.exe', [
      '-NoProfile',
      '-ExecutionPolicy',
      'Bypass',
      '-File',
      path.join(projectRoot, 'scripts', 'windows', 'start-tunnel-bot.ps1'),
      ...rest,
    ]);
  } else {
    execOrExit('bash', [path.join(projectRoot, 'scripts', 'publish', 'start-tunnel-bot.sh'), ...rest]);
  }
} else if (mode === 'win') {
  const [psName, ...psArgs] = rest;
  if (!psName) {
    console.error('Usage: node scripts/run.mjs win <script-name.ps1> [args...]');
    process.exit(1);
  }
  if (!isWin) {
    console.error(`⚠️ scripts/windows/${psName} 是 Windows 專用腳本，請在 Windows 電腦上執行！`);
    process.exit(1);
  }
  execOrExit('powershell.exe', [
    '-NoProfile',
    '-ExecutionPolicy',
    'Bypass',
    '-File',
    path.join(projectRoot, 'scripts', 'windows', psName),
    ...psArgs,
  ]);
} else {
  console.error(`❌ 不支援的模式: ${mode}`);
  process.exit(1);
}
