// Submit a video job to i2v.ai and poll it. Node 20+ (global fetch).
// Contract: POST /jobs/createTask -> {taskId}; GET /jobs/recordInfo?taskId= -> {status, output}
const KEY = process.env.I2V_API_KEY;
const BASE = "https://i2v.ai/api/v1";

if (!KEY) {
  console.error("Set I2V_API_KEY first (create one at https://i2v.ai/api-keys)");
  process.exit(1);
}

const headers = { Authorization: `Bearer ${KEY}`, "Content-Type": "application/json" };

async function main() {
  const created = await (await fetch(`${BASE}/jobs/createTask`, {
    method: "POST",
    headers,
    body: JSON.stringify({
      model: "wan-3-0",
      inputs: { prompt: "a fox running through fresh snow, cinematic", resolution: "720p", duration: 5 },
    }),
  })).json();

  const taskId = created.taskId;
  if (!taskId) {
    console.error("No taskId:", JSON.stringify(created).slice(0, 400));
    process.exit(1);
  }
  console.log("taskId", taskId);

  let delay = 3000;
  for (let attempt = 0; attempt < 40; attempt++) {
    await new Promise((r) => setTimeout(r, delay));
    const state = await (await fetch(`${BASE}/jobs/recordInfo?taskId=${encodeURIComponent(taskId)}`, { headers })).json();
    console.log(`[${attempt}] ${state.status}`);
    if (state.status === "success") {
      for (const item of state.output ?? []) console.log(item.url);
      return;
    }
    if (state.status === "fail") {
      console.error(JSON.stringify(state.error).slice(0, 400));
      process.exit(1);
    }
    delay = Math.min(delay * 1.5, 15000);
  }
  console.error("Timed out waiting for the job");
  process.exit(1);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});