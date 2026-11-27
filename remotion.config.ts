import fs from "fs";
import { Config } from "@remotion/cli/config";

Config.setVideoImageFormat("jpeg");
Config.setOverwriteOutput(true);

// En los entornos de Claude Code en la nube ya hay un Chromium instalado:
// lo usamos para no tener que descargar otro navegador.
const chromiumNube = "/opt/pw-browsers/chromium";
if (fs.existsSync(chromiumNube)) {
  Config.setBrowserExecutable(chromiumNube);
}
