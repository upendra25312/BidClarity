import { spawn, spawnSync } from "node:child_process";
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const backend = path.join(root, "services/backend");
const require = createRequire(import.meta.url);
const python = path.join(
  backend,
  ".venv",
  process.platform === "win32" ? "Scripts/python.exe" : "bin/python",
);
const env = {
  ...process.env,
  UV_CACHE_DIR: path.join(root, ".cache/uv"),
  NEXT_TELEMETRY_DISABLED: "1",
};
if (existsSync(path.join(root, ".tools/python")))
  env.UV_PYTHON_INSTALL_DIR = path.join(root, ".tools/python");
mkdirSync(path.join(root, ".local"), { recursive: true });

function run(command, args, cwd = root) {
  const result = spawnSync(command, args, {
    cwd,
    env,
    stdio: "inherit",
    windowsHide: true,
  });
  if (result.error)
    throw new Error(`${command} unavailable: ${result.error.message}`);
  if (result.status !== 0)
    throw new Error(`${command} ${args.join(" ")} exited ${result.status}`);
}
function runAsync(command, args, cwd = root) {
  return new Promise((resolve, reject) => {
    const child = spawn(command, args, {
      cwd,
      env,
      stdio: "inherit",
      windowsHide: true,
    });
    child.on("error", reject);
    child.on("exit", (code) =>
      code === 0 ? resolve() : reject(new Error(`${command} exited ${code}`)),
    );
  });
}
function py(args, cwd = backend) {
  if (!existsSync(python))
    throw new Error(
      "Install uv and run: uv sync --project services/backend --locked",
    );
  run(python, args, cwd);
}
function bin(packageName, file, args, cwd = root) {
  run(
    process.execPath,
    [
      path.join(
        path.dirname(require.resolve(`${packageName}/package.json`)),
        file,
      ),
      ...args,
    ],
    cwd,
  );
}
function migrate() {
  py(["-m", "alembic", "upgrade", "head"]);
}

function stopChildren(children) {
  for (const child of children) {
    if (!child.pid) continue;
    child.kill("SIGTERM");
    child.unref();
  }
}

async function main() {
  const command = process.argv[2];
  if (command === "dev") {
    const check = spawnSync("docker", ["compose", "version"], {
      env,
      windowsHide: true,
    });
    if (check.status !== 0)
      throw new Error(
        "Docker Compose is required. For SQLite fixture mode use npm run dev:local.",
      );
    run("docker", ["compose", "-f", "compose.dev.yml", "up", "--build"]);
  } else if (command === "dev:local" || command === "dev:private") {
    env.BC_MODE = command === "dev:private" ? "local_private" : "local_fixture";
    env.NEXT_PUBLIC_BC_WEB_MODE = env.BC_MODE;
    migrate();
    const children = [
      spawn(
        python,
        [
          "-m",
          "uvicorn",
          "bidclarity.main:app",
          "--host",
          "127.0.0.1",
          "--port",
          "8000",
          "--no-access-log",
        ],
        { cwd: backend, env, stdio: "inherit", windowsHide: true },
      ),
      spawn(
        process.execPath,
        [
          require.resolve("next/dist/bin/next"),
          "dev",
          "--hostname",
          "127.0.0.1",
        ],
        {
          cwd: path.join(root, "apps/web"),
          env,
          stdio: "inherit",
          windowsHide: true,
        },
      ),
    ];
    if (command === "dev:local")
      children.push(
        spawn(python, ["-m", "bidclarity.worker"], {
          cwd: backend,
          env,
          stdio: "inherit",
          windowsHide: true,
        }),
      );
    let stopping = false;
    function stop(code = 0) {
      if (stopping) return;
      stopping = true;
      stopChildren(children);
      process.exit(code);
    }
    for (const child of children) {
      child.on("error", () => stop(1));
      child.on("exit", (code) => {
        if (!stopping) stop(code || 0);
      });
    }
    process.on("SIGINT", () => stop());
    process.on("SIGTERM", () => stop());
  } else if (command === "test:e2e") {
    env.BC_MODE = "local_fixture";
    env.BC_RESEARCH_MODE = "fixture";
    env.BC_DATABASE_URL = `sqlite:///${path.join(root, ".local/e2e-fixture.db").replaceAll("\\", "/")}`;
    migrate();
    const children = [
      spawn(
        python,
        [
          "-m",
          "uvicorn",
          "bidclarity.main:app",
          "--host",
          "127.0.0.1",
          "--port",
          "8000",
          "--no-access-log",
        ],
        {
          cwd: backend,
          env,
          stdio: "ignore",
          windowsHide: true,
        },
      ),
      spawn(python, ["-m", "bidclarity.worker"], {
        cwd: backend,
        env,
        stdio: "ignore",
        windowsHide: true,
      }),
      spawn(
        process.execPath,
        [
          require.resolve("next/dist/bin/next"),
          "dev",
          "--hostname",
          "127.0.0.1",
        ],
        {
          cwd: path.join(root, "apps/web"),
          env,
          stdio: "ignore",
          windowsHide: true,
        },
      ),
    ];
    try {
      let ready = false;
      for (let attempt = 0; attempt < 120; attempt++) {
        if (children.some((child) => child.exitCode !== null))
          throw new Error("A fixture service exited before browser checks");
        try {
          const response = await fetch("http://127.0.0.1:3000/api/v1/health", {
            signal: AbortSignal.timeout(1000),
          });
          if (response.ok && (await response.json()).worker_ready) {
            ready = true;
            break;
          }
        } catch {
          /* Wait for local services. */
        }
        await new Promise((resolve) => setTimeout(resolve, 500));
      }
      if (!ready)
        throw new Error(
          "Fixture services did not become healthy within 60 seconds",
        );
      await runAsync(process.execPath, [
        path.join(
          path.dirname(require.resolve("@playwright/test/package.json")),
          "cli.js",
        ),
        "test",
        ...process.argv.slice(3),
      ]);
    } finally {
      stopChildren(children);
    }
  } else if (command === "private:setup") {
    const username = process.argv[3];
    if (!username || process.argv.length !== 4)
      throw new Error("Usage: npm run private:setup -- <username>");
    if (env.BC_PRIVATE_PROCESSING_APPROVED !== "true")
      throw new Error(
        "Record client processing approval before private setup and set BC_PRIVATE_PROCESSING_APPROVED=true",
      );
    if (env.BC_PRIVATE_ENCRYPTION_KEY)
      throw new Error(
        "Use a protected key file for private setup, not an environment key",
      );
    env.BC_MODE = "local_private";
    env.BC_PRIVATE_HOSTNAME ||= "127.0.0.1";
    env.BC_PRIVATE_ENCRYPTION_KEY_FILE ||= ".local/private.key";
    const defaultKey = path.join(root, ".local/private.key");
    const keyFile = path.isAbsolute(env.BC_PRIVATE_ENCRYPTION_KEY_FILE)
      ? env.BC_PRIVATE_ENCRYPTION_KEY_FILE
      : path.join(root, env.BC_PRIVATE_ENCRYPTION_KEY_FILE);
    if (!existsSync(keyFile)) {
      if (
        keyFile !== defaultKey ||
        existsSync(path.join(root, ".local/bidclarity-private.db"))
      )
        throw new Error(
          "Private database or custom key path exists without its key; restore the original key before setup",
        );
      py(["-m", "bidclarity.private_admin", "generate-key"]);
    }
    migrate();
    py(["-m", "bidclarity.private_admin", "add-user", username]);
    console.log(
      "Local private account ready. Run npm run dev:private, then open http://127.0.0.1:3000/private on this laptop.",
    );
  } else if (command === "private:lan-preflight") {
    py(["-m", "bidclarity.private_admin", "prepare-lan-host"]);
  } else if (command === "db:migrate") migrate();
  else if (command === "private:admin")
    py(["-m", "bidclarity.private_admin", ...process.argv.slice(3)]);
  else if (command === "private:health") {
    const response = await fetch(
      "http://127.0.0.1:3000/api/v1/private/health",
      {
        signal: AbortSignal.timeout(5000),
      },
    );
    if (!response.ok)
      throw new Error(`Private health returned ${response.status}`);
    console.log(JSON.stringify(await response.json()));
  } else if (command === "lint") {
    bin("@biomejs/biome", "bin/biome", ["check", "."]);
    py([
      "-m",
      "ruff",
      "check",
      "src",
      "tests",
      "migrations",
      "../../evals/scorers",
    ]);
  } else if (command === "typecheck") {
    bin("typescript", "bin/tsc", ["--noEmit", "-p", "apps/web/tsconfig.json"]);
    py(["-m", "mypy", "--platform", "linux", "src/bidclarity"]);
    py(["-m", "mypy", "--platform", "win32", "src/bidclarity"]);
  } else if (command === "test")
    py([
      "-m",
      "pytest",
      "-q",
      "--tb=short",
      `--basetemp=${path.join(root, ".local", "pytest")}`,
    ]);
  else if (command === "build") {
    bin("next", "dist/bin/next", ["build"], path.join(root, "apps/web"));
    run("uv", [
      "build",
      "--project",
      backend,
      "--out-dir",
      path.join(root, "dist/backend"),
    ]);
  } else if (
    command === "contracts:generate" ||
    command === "contracts:check"
  ) {
    const paths = [
      "contracts/openapi.json",
      "apps/web/src/lib/api/generated/schema.d.ts",
    ];
    const before = paths.map((p) =>
      existsSync(path.join(root, p))
        ? readFileSync(path.join(root, p), "utf8")
        : null,
    );
    py(["-m", "bidclarity.contracts"]);
    bin("openapi-typescript", "bin/cli.js", [
      "contracts/openapi.json",
      "-o",
      paths[1],
    ]);
    if (command === "contracts:check") {
      const changed = paths.filter(
        (p, i) => readFileSync(path.join(root, p), "utf8") !== before[i],
      );
      for (let i = 0; i < paths.length; i++)
        if (before[i] !== null)
          writeFileSync(path.join(root, paths[i]), before[i]);
      if (changed.length)
        throw new Error(
          `Generated contract drift: ${changed.join(", ")}. Run npm run contracts:generate.`,
        );
    }
  } else if (command === "rules:check")
    py(["-m", "bidclarity.contracts", "--rules"]);
  else if (command === "evals:check")
    py([path.join(root, "evals/scorers/check_dataset.py")]);
  else if (command === "research:smoke")
    py(["-m", "bidclarity.integrations.learn", ...process.argv.slice(3)]);
  else if (command === "research:job-smoke")
    py(["tests/manual_live_refresh_smoke.py"]);
  else if (command === "demo:reset") py(["-m", "bidclarity.maintenance"]);
  else if (command === "health:check") {
    const response = await fetch("http://127.0.0.1:3000/api/v1/health", {
      signal: AbortSignal.timeout(5000),
    });
    if (!response.ok)
      throw new Error(`Web/API health returned ${response.status}`);
    const health = await response.json();
    console.log(JSON.stringify(health, null, 2));
    if (!health.worker_ready)
      throw new Error("Worker heartbeat is absent or older than 15 seconds");
  } else throw new Error(`Unknown command: ${command}`);
}
main().catch((error) => {
  console.error(error.message);
  process.exitCode = 1;
});
