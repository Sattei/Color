const express = require("express");
const path = require("path");

const { buildFcpxml } = require("./lib/fcpxml");
const { bundleArtifacts } = require("./lib/zipper");

const app = express();
app.use(express.json());

app.get("/health", (_req, res) => {
  res.json({ service: "export-engine", status: "ok" });
});

app.post("/export/fcpxml", async (req, res) => {
  try {
    const { job, scenes = [], lut_results: lutResults = [] } = req.body;
    const xml = await buildFcpxml(job, scenes, lutResults);
    res.type("application/xml").send(xml);
  } catch (error) {
    res.status(400).json({ error: error.message });
  }
});

app.post("/export/archive", async (req, res) => {
  try {
    const { job = {}, manifest = {} } = req.body;
    const archivePath = path.join("/data", `${job.job_id || "color-job"}.zip`);
    await bundleArtifacts(archivePath, {
      "manifest.json": JSON.stringify(manifest, null, 2),
    });
    res.json({ archive_path: archivePath });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

app.listen(3001, () => {
  console.log("color export engine listening on :3001");
});
