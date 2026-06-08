const fs = require("fs");
const path = require("path");
const archiver = require("archiver");

async function bundleArtifacts(outputPath, files) {
  await fs.promises.mkdir(path.dirname(outputPath), { recursive: true });

  return new Promise((resolve, reject) => {
    const stream = fs.createWriteStream(outputPath);
    const archive = archiver("zip", { zlib: { level: 9 } });

    stream.on("close", () => resolve(outputPath));
    archive.on("error", (error) => reject(error));

    archive.pipe(stream);
    Object.entries(files).forEach(([name, contents]) => {
      archive.append(contents, { name });
    });
    archive.finalize();
  });
}

module.exports = { bundleArtifacts };
