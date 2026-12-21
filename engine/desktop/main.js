// Electron shell: starts the local studio server and shows it in a window. Needs: cd desktop && npm install && npm start
const { app, BrowserWindow, shell } = require("electron");
app.whenReady().then(async () => { process.env.SYNTHIXX_NODE = process.execPath; const { serve } = await import("./local.mjs"); const { port } = await serve(0);
  const w = new BrowserWindow({ width: 1400, height: 900, backgroundColor: "#0f1220", title: "Synthixx Studio" }); w.loadURL(`http://127.0.0.1:${port}/`); w.webContents.setWindowOpenHandler(({ url }) => { shell.openExternal(url); return { action: "deny" }; }); });
app.on("window-all-closed", () => app.quit());
