const { Builder } = require("xml2js");

async function buildFcpxml(job = {}, scenes = [], lutResults = []) {
  const lutByScene = new Map(lutResults.map((item) => [item.scene_id, item]));

  const project = {
    fcpxml: {
      $: { version: "1.11" },
      resources: [
        {
          format: [
            {
              $: {
                id: "r1",
                name: "FFVideoFormat1080p24",
                frameDuration: "100/2400s",
                width: "1920",
                height: "1080",
                colorSpace: "1-1-1 (Rec. 709)",
              },
            },
          ],
        },
      ],
      library: [
        {
          event: [
            {
              $: { name: `COLOR ${job.job_id || "Job"}` },
              project: [
                {
                  $: { name: `Grade ${job.preset || "Balanced"}` },
                  sequence: [
                    {
                      $: { format: "r1", duration: "0s", tcStart: "0s", tcFormat: "NDF" },
                      spine: [
                        {
                          assetClip: scenes.map((scene, index) => ({
                            $: {
                              name: scene.id,
                              ref: "r1",
                              offset: `${index}s`,
                              duration: "1s",
                              start: `${scene.start_frame || 0}/24s`,
                            },
                            note: [
                              `LUT: ${(lutByScene.get(scene.id) || {}).cube_path || "none"}`,
                            ],
                          })),
                        },
                      ],
                    },
                  ],
                },
              ],
            },
          ],
        },
      ],
    },
  };

  const builder = new Builder({ headless: false, renderOpts: { pretty: true } });
  return builder.buildObject(project);
}

module.exports = { buildFcpxml };
