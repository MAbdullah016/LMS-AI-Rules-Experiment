#!/usr/bin/env node
/**
 * Windows-friendly entry for package.json "prepare" — runs ai-rules-sync/sync.sh via Git Bash.
 */
import { spawnSync } from "node:child_process";
import { existsSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const syncSh = join(root, "ai-rules-sync", "sync.sh");

const bashCandidates = [
  process.env.SHELL,
  "C:\\Program Files\\Git\\bin\\bash.exe",
  "C:\\Program Files (x86)\\Git\\bin\\bash.exe",
  "bash",
].filter(Boolean);

if (!existsSync(syncSh)) {
  console.warn("ai-rules-sync/sync.sh missing — skipping ai-rules sync");
  process.exit(0);
}

let lastErr;
for (const bash of bashCandidates) {
  if (bash.includes("\\") && !existsSync(bash)) continue;
  const r = spawnSync(bash, [syncSh], { cwd: root, stdio: "inherit", shell: false });
  if (r.error) {
    lastErr = r.error;
    continue;
  }
  process.exit(r.status ?? 1);
}

console.error("Could not run ai-rules sync (install Git Bash or add bash to PATH).", lastErr);
process.exit(1);