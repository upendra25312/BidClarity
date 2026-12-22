import { spawnSync } from "node:child_process";
import { readFileSync } from "node:fs";
import path from "node:path";

const root = path.resolve(import.meta.dirname, "..");
const tracked = spawnSync(
  "git",
  ["ls-files", "--cached", "--others", "--exclude-standard", "-z"],
  { cwd: root, encoding: "utf8", windowsHide: true },
);
if (tracked.status !== 0) throw new Error("Cannot enumerate repository files");

const paths = [...new Set(tracked.stdout.split("\0").filter(Boolean))];
const forbiddenPath =
  /(^|\/)(?:\.env(?:\..+)?|.*\.(?:db|sqlite|sqlite3|pem|key)|terraform\.tfstate(?:\..*)?)$/i;
const secret =
  /-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|\b(?:sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})\b/;
const failures = [];
for (const relative of paths) {
  const normal = relative.replaceAll("\\", "/");
  if (normal !== ".env.example" && forbiddenPath.test(normal)) {
    failures.push(`${normal}: private file is included in repository`);
    continue;
  }
  if (/\.(?:png|jpg|jpeg|ico|woff2?|xlsx|zip|pdf)$/i.test(normal)) continue;
  const content = readFileSync(path.join(root, relative));
  if (content.includes(0) || content.length > 2_000_000) continue;
  if (secret.test(content.toString("utf8")))
    failures.push(`${normal}: possible credential material`);
}
if (failures.length) throw new Error(failures.join("\n"));
console.log(
  `Checked ${paths.length} repository files for private paths and key patterns`,
);
