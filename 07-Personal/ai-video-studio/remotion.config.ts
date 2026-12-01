import fs from 'node:fs';
import path from 'node:path';
import { Config } from '@remotion/cli/config';

Config.setVideoImageFormat('jpeg');
Config.setOverwriteOutput(true);
Config.setPixelFormat('yuv420p');

// Auto-detect project-local Chrome Headless Shell if previously downloaded
const localBrowserRoot = path.join(process.cwd(), '.remotion', 'chrome-headless-shell');
if (fs.existsSync(localBrowserRoot)) {
  for (const versionDir of fs.readdirSync(localBrowserRoot)) {
    const candidate = path.join(
      localBrowserRoot,
      versionDir,
      'mac-arm64',
      'chrome-headless-shell-mac-arm64',
      'chrome-headless-shell'
    );
    if (fs.existsSync(candidate)) {
      Config.setBrowserExecutable(candidate);
      break;
    }
  }
}
