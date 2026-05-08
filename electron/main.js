// =============================================================================
// electron/main.js — Nyaya Setu Desktop Wrapper
// Starts the Streamlit Python backend, then shows it in an Electron window.
// =============================================================================

const { app, BrowserWindow, shell, dialog } = require("electron");
const { spawn } = require("child_process");
const path = require("path");
const http = require("http");

const STREAMLIT_PORT = 8501;
const STREAMLIT_URL  = `http://localhost:${STREAMLIT_PORT}`;

let mainWindow   = null;
let streamlitProc = null;

// ── Find Python ───────────────────────────────────────────────────────────────
function getPythonCmd() {
  // Windows: try "python", fallback "python3"
  // Mac/Linux: prefer "python3"
  return process.platform === "win32" ? "python" : "python3";
}

// ── Start Streamlit ───────────────────────────────────────────────────────────
function startStreamlit() {
  // The app.py lives next to the electron/ folder → one level up
  const appDir  = path.join(__dirname, "..");
  const appPy   = path.join(appDir, "app.py");
  const python  = getPythonCmd();

  const args = [
    "-m", "streamlit", "run", appPy,
    "--server.port", String(STREAMLIT_PORT),
    "--server.headless", "true",
    "--server.enableCORS", "false",
    "--server.enableXsrfProtection", "false",
    "--browser.gatherUsageStats", "false"
  ];

  console.log(`Starting: ${python} ${args.join(" ")}`);
  console.log(`Working dir: ${appDir}`);

  streamlitProc = spawn(python, args, {
    cwd: appDir,
    stdio: ["ignore", "pipe", "pipe"],
    // Windows needs shell:true to find python in PATH
    shell: process.platform === "win32"
  });

  streamlitProc.stdout.on("data", (data) => {
    console.log("[Streamlit]", data.toString().trim());
  });

  streamlitProc.stderr.on("data", (data) => {
    const msg = data.toString().trim();
    // Streamlit prints normal startup info to stderr — don't treat as error
    console.log("[Streamlit stderr]", msg);
  });

  streamlitProc.on("error", (err) => {
    console.error("Failed to start Streamlit:", err.message);
    dialog.showErrorBox(
      "Nyaya Setu — Startup Error",
      `Could not start the Python backend.\n\nError: ${err.message}\n\n` +
      `Make sure Python is installed and you have run:\n  pip install -r requirements.txt`
    );
  });

  streamlitProc.on("exit", (code, signal) => {
    if (code !== 0 && code !== null) {
      console.error(`Streamlit exited with code ${code}`);
    }
  });
}

// ── Wait for Streamlit to be ready ────────────────────────────────────────────
function waitForStreamlit(retries = 40, delay = 1000) {
  return new Promise((resolve, reject) => {
    const attempt = (remaining) => {
      http.get(STREAMLIT_URL, (res) => {
        if (res.statusCode < 500) {
          resolve();
        } else {
          retry(remaining);
        }
      }).on("error", () => {
        retry(remaining);
      });
    };

    const retry = (remaining) => {
      if (remaining <= 0) {
        reject(new Error("Streamlit did not start in time."));
        return;
      }
      setTimeout(() => attempt(remaining - 1), delay);
    };

    attempt(retries);
  });
}

// ── Create the Electron window ────────────────────────────────────────────────
function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1280,
    height: 820,
    minWidth: 900,
    minHeight: 600,
    title: "Nyaya Setu — Legal AI Assistant",
    icon: path.join(__dirname, "..", "assets", getIconName()),
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
    },
    backgroundColor: "#0f1117",  // Match app dark background
    show: false                   // Show only after content loads
  });

  mainWindow.loadURL(STREAMLIT_URL);

  // Show window once page is ready (avoids white flash)
  mainWindow.once("ready-to-show", () => {
    mainWindow.show();
  });

  // Open external links in the real browser, not Electron
  mainWindow.webContents.setWindowOpenHandler(({ url }) => {
    shell.openExternal(url);
    return { action: "deny" };
  });

  mainWindow.on("closed", () => {
    mainWindow = null;
  });
}

function getIconName() {
  if (process.platform === "win32") return "icon.ico";
  if (process.platform === "darwin") return "icon.icns";
  return "icon.png";
}

// ── App lifecycle ─────────────────────────────────────────────────────────────
app.whenReady().then(async () => {
  startStreamlit();

  // Show a loading window while Streamlit boots
  mainWindow = new BrowserWindow({
    width: 480,
    height: 300,
    resizable: false,
    frame: false,
    backgroundColor: "#0f1117",
    webPreferences: { nodeIntegration: false }
  });

  // Inline loading screen
  mainWindow.loadURL(`data:text/html;charset=utf-8,
    <html>
    <body style="margin:0;background:#0f1117;display:flex;flex-direction:column;
                 align-items:center;justify-content:center;height:100vh;
                 font-family:sans-serif;color:#e8e6e1;">
      <div style="font-size:48px;margin-bottom:16px;">⚖️</div>
      <div style="font-size:11px;letter-spacing:.12em;color:#9fe1cb;
                  text-transform:uppercase;margin-bottom:8px;">न्याय सेतु</div>
      <div style="font-size:24px;font-weight:700;margin-bottom:12px;">Nyaya Setu</div>
      <div style="font-size:13px;color:#a0a0c0;margin-bottom:24px;">
        Starting AI engine — please wait...
      </div>
      <div style="width:200px;height:4px;background:#1e2030;border-radius:2px;overflow:hidden;">
        <div style="width:40%;height:100%;background:#0f6e56;
                    animation:slide 1.4s ease-in-out infinite alternate;border-radius:2px;">
        </div>
      </div>
      <style>
        @keyframes slide {
          from { margin-left:0; width:40%; }
          to   { margin-left:60%; width:40%; }
        }
      </style>
    </body>
    </html>
  `);

  try {
    await waitForStreamlit();
    // Close loading splash and open the real window
    if (mainWindow) mainWindow.close();
    createWindow();
  } catch (err) {
    dialog.showErrorBox(
      "Nyaya Setu — Could Not Start",
      `The backend did not start.\n\nPlease make sure:\n` +
      `1. Python is installed\n` +
      `2. You ran: pip install -r requirements.txt\n` +
      `3. Ollama is running (ollama serve)\n\n` +
      `Error: ${err.message}`
    );
    app.quit();
  }
});

app.on("window-all-closed", () => {
  // Kill Streamlit when the window closes
  if (streamlitProc) {
    streamlitProc.kill();
    streamlitProc = null;
  }
  app.quit();
});

app.on("activate", () => {
  // macOS: re-open window if dock icon is clicked
  if (BrowserWindow.getAllWindows().length === 0) {
    createWindow();
  }
});

app.on("before-quit", () => {
  if (streamlitProc) {
    streamlitProc.kill();
  }
});
