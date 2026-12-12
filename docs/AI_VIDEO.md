# Optional AI video clips on a rented GPU

AI Creator OS normally makes every visual with procedural motion graphics on your CPU, for $0.
This option, which is **off unless you pick it for a run**, replaces scene backgrounds with clips
from an open-source video model running on a GPU that you rent. Charts, titles, numbers and
captions are still drawn by the motion-graphics renderer on top, so data scenes stay exact.

Nothing about the normal workflow changes: a run without `visuals: "ai_video"` never calls
the GPU provider, never waits for a GPU and costs the same as before. Approval and upload work
exactly as before: nothing is uploaded until you approve it on the Publishing page.

> Status: the app side (job handling, fallbacks, budgets, rendering, dashboard, MCP option) is
> tested end to end with a stand-in GPU that makes test clips with ffmpeg. The GPU worker in
> `gpu-worker/` has **not been run on a real GPU**. Expect to adjust it (diffusers version, model
> ids) the first time you try it on your own provider account.

## How it works

```
keyframes ──► ai_clips ──► render_scenes ──► edit ──► shorts ──► … ──► approval
               │  submits one job per clip to the provider, then frees the worker
               │  (run status "awaiting_gpu"); a poller re-queues the run every
               │  CREATOR_OS_VIDEO_GEN_POLL_SECONDS to collect finished clips
               ▼
       data/runs/<run>/ai_video/manifest.json   (every job, its state and cost)
```

- **One clip per scene**, or up to three for long scenes, so clips need little slow-motion.
  Shorts get their own vertical clips (hook, each fact, payoff) when
  `CREATOR_OS_VIDEO_GEN_AI_SHORTS=true`.
- **Start image:** `auto` sends the scene's keyframe for picture scenes (maps, waves, orbits)
  and a text prompt for the rest; `keyframe` always sends the keyframe; `text` never does.
- **Overlay:** `auto` keeps the motion-graphics chart/title on top of AI footage for data
  scenes (titles, stats, timelines, comparisons, quotes) and shows the AI clip with only a light
  scrim and captions for picture scenes. `always` and `never` are the other choices.
- **The manifest is the memory.** After a restart, a pause or a crash, the step reads it and
  polls jobs it already submitted. It never submits (or pays for) the same clip twice.
- The finished upload keeps `containsSyntheticMedia=true` (it was already on for the AI voice),
  and the description says the visuals include AI-generated footage. YouTube requires that
  disclosure for realistic AI scenes and for altered depictions of real events. Compliance
  blocks a video with AI clips if either is missing. No on-screen label is added.

## What happens when something goes wrong

The AI step can never fail a run. Each problem falls back to motion graphics for the affected
clips and the rest of the run carries on:

| Problem | What the app does |
|---|---|
| A clip fails | Retried up to `CLIP_RETRIES` times, then that scene uses motion graphics |
| The worker says the request can never work (bad input, 400/404/413/422) | No retry; that clip uses motion graphics |
| A clip runs past `CLIP_TIMEOUT_S` | Cancelled on the provider and charged for the time it ran; that scene uses motion graphics |
| Wrong or missing API key (401/403) | Nothing more is sent; clips already on the GPU are still collected; the rest use motion graphics and the run note says to check the key |
| No provider set up, or the GPU can't be reached | Waits up to `WAIT_FOR_GPU_MINUTES`, then all clips use motion graphics |
| The whole step runs past `MAX_MINUTES_PER_VIDEO` | Finished clips are collected first; jobs still running are cancelled and charged for the time they ran |
| The budget can't cover every clip | Decided before anything is sent: picture scenes first, then whole Shorts, then data scenes, spread through the video (see "When the budget doesn't cover every clip"); the rest use motion graphics |
| Clips cost more than planned and the next one would pass the per-video cap, the monthly GPU budget or the global budget | Nothing more is sent; clips already on the GPU are paid for, so they are still collected; the rest use motion graphics |
| A finished clip can't be read or conformed | That scene uses motion graphics |
| You cancel the run | Clips still on the GPU are cancelled (best effort) and charged for the time they ran |
| You pause the run | Clips already on the GPU finish; they're collected when you resume |

The Publishing page shows how many clips came from the model, what they cost and why any fell
back. `get_run_status` in the MCP tools shows the same summary.

## Choosing a provider

Two kinds of rented compute are supported. Prices are list prices checked in December 2026 and
change often: check the provider's page before you set `USD_PER_HOUR`.

| | Pay-per-second serverless | Hourly GPU machine |
|---|---|---|
| Supported provider | RunPod Serverless (`runpod_serverless`) | Any machine running `gpu-worker/server.py` (`http_worker`); RunPod Pods can also be started and stopped by the app |
| You pay for | Each worker from its cold start, through the clip, to the end of its idle window | Every hour the machine is on, busy or idle |
| Example price | RTX 4090 about $1.34/h, A100 80 GB about $2.99/h, H100 about $5.89/h (RunPod serverless flex) | RunPod Pods: RTX 4090 about $0.34/h community or $0.89/h secure; A100 80 GB about $1.19 to $2.09/h |
| Parallel clips | Up to `MAX_PARALLEL_JOBS` workers at once | One clip at a time per machine |
| Good for | Occasional videos, no idle cost | Many videos in a batch; cheaper per GPU hour but slower |

Modal (L40S about $1.99/h, A100 about $2.69/h) and other serverless GPU services can run the
same worker code, but the app has no adapter for them yet; the `http_worker` mode works with any
host that exposes the worker over HTTPS.

The app does not create accounts, sign in to providers or rent anything for you. You create the
account, the endpoint or pod, and paste the key.

## Quality profiles

| Profile | Model | Clip | Licence | Planning figure per clip |
|---|---|---|---|---|
| `fast` | Lightricks LTX-2.5 (distilled, 8 steps) | 960×544, ~5 s at 24 fps | LTX-2 Community License: free commercial use under $10M yearly revenue | ~90 GPU s |
| `standard` (default) | Wan 2.2 TI2V-5B | 1280×704, ~5 s at 24 fps | Apache-2.0 | ~420 GPU s on a 24 GB card |
| `high` | Wan 2.2 A14B (T2V / I2V) | 1280×720, ~5 s at 16 fps | Apache-2.0 | ~900 GPU s; needs an 80 GB card |

The GPU-seconds figures come from model cards and public benchmarks, not from measurements
here; they are what the cost estimate uses. Tencent's HunyuanVideo 1.5 is not a default because
its licence excludes the EU, UK and South Korea.

No model is guaranteed to look right. AI clips can show wrong details, warped hands, garbled text
or faces that look like real people, and they don't know what a real event looked like. Watch
every AI scene before you approve, and keep the motion-graphics overlay for anything that has to
be accurate. Nothing here predicts views or channel growth.

You can change or add profiles with `CREATOR_OS_VIDEO_GEN_PROFILES` (JSON, merged over the
defaults), for example:

```
CREATOR_OS_VIDEO_GEN_PROFILES={"standard": {"steps": 30}, "cheap": {"model": "Wan-AI/Wan2.2-TI2V-5B-Diffusers", "width": 832, "height": 480, "frames": 121, "fps": 24, "steps": 25, "guidance": 5.0, "est_gpu_s_per_clip": 200, "license": {"license": "Apache-2.0", "commercial_use": true}}}
```

## Expected cost

A 6-minute video is roughly 45 long-form clips plus about 10 for two Shorts. At the default
prices (serverless RTX 4090 at $1.34/h; A100 at $2.99/h for `high`):

| Profile | Per clip | About 55 clips | With the default $5 per-video cap |
|---|---|---|---|
| `fast` | ~$0.03 | ~$1.80 | all clips AI |
| `standard` | ~$0.16 | ~$8.60 | about 30 clips AI, picked as described below; the rest motion graphics |
| `high` | ~$0.75 | ~$41 | about 6 clips AI, for picture scenes |

Cold starts, model downloads and idle time are not in these figures, but the spending caps count
them as they happen. When you start an AI run, the dashboard and the API show the estimate.

### When the budget doesn't cover every clip

Before anything is sent, the app works out how many clips the tightest limit covers (the
per-video cap, what's left of the monthly GPU budget, or what's left of the global daily and
monthly budgets) at the planning figure per clip, and picks them in this order:

1. Scenes where the footage is the picture (maps, waves, orbits).
2. Whole Shorts, in order.
3. Data scenes (titles, numbers, timelines, comparisons, quotes), where the chart is drawn over
   the footage anyway.

Each scene and each Short gets all of its clips or none. Within each group the picks are spread
through the video (the first scene, the middle, then the quarters, and so on) instead of being
taken from the start, so a short budget gives a mix through the whole video rather than AI
footage at the start and motion graphics at the end. Clips that aren't picked are marked as
motion graphics straight away, with the reason on the approval page. If clips turn out to cost
more than planned, the cap still stops sending during the run, and the clips left out are the
ones lowest in this order.

With paid calls switched off, or a global budget already used up, nothing is planned and the
GPU is never contacted, so an hourly machine isn't started.

### How spending is counted

The caps and the Financial page use what the provider bills, recorded under `gpu:<provider>`:

- **RunPod Serverless** bills a worker from the moment it starts until it scales down. For each
  clip the app counts the run time RunPod reports (`executionTime`), plus the wait before it ran
  (`delayTime`, which holds the cold start), plus the idle window after it
  (`VIDEO_GEN_SERVERLESS_IDLE_S`, set it to your endpoint's idle timeout). `delayTime` also
  includes time spent queueing, which RunPod doesn't bill, so the count errs on the high side and
  the caps stop a little early rather than late. Keep `MAX_PARALLEL_JOBS` at or below your
  endpoint's maximum workers so clips don't queue behind each other.
- **A RunPod Pod the app starts and stops** (`http_worker` with `RUNPOD_POD_ID`) is counted by its
  running time: from the start request (booting and the model download included) until the app
  stops it after `IDLE_STOP_MINUTES`, or until RunPod's own stop time. Time during a run counts
  toward that run's per-video cap; idle time between runs counts toward the monthly budgets.
- **A machine the app doesn't start** (`http_worker` without a pod id) is counted by the clip time
  the worker reports, because the app can't see when the machine is on. Your real bill is higher.
- **Jobs the app stops** (a clip timeout, the time limit, or cancelling the run) are charged for
  the time they ran, counted from the check before they were first seen running.
- When a cap is reached, clips already on the GPU are kept and collected, since they're paid for.
  Only clips that haven't been sent fall back to motion graphics.

These are the app's own counts, not your invoice: check the provider's billing page after your
first few videos.

### Default limits and why

| Setting | Default | Why |
|---|---|---|
| `VIDEO_GEN_MAX_USD_PER_VIDEO` | `5.00` | Small faceless channels typically earn little or nothing per video for months; keeping each video under a few dollars lets you try AI visuals on 6 to 8 videos a month without much risk |
| `VIDEO_GEN_MONTHLY_BUDGET_USD` | `40.00` | About two videos a week at the cap |
| `VIDEO_GEN_MAX_MINUTES_PER_VIDEO` | `180` | The rest of the pipeline takes minutes; three hours keeps a run finishing the same day |
| `VIDEO_GEN_CLIP_TIMEOUT_S` | `1200` | Twice the slowest planning figure for `standard`, to allow for queues and cold starts |
| `VIDEO_GEN_CLIP_RETRIES` | `2` | Most failures are transient; more retries mostly pay for the same failure |
| `VIDEO_GEN_MAX_PARALLEL_JOBS` | `3` | Finishes a typical video in about 2 hours on `standard` without many workers at once |
| `VIDEO_GEN_WAIT_FOR_GPU_MINUTES` | `15` | Long enough for a cold start, short enough not to hold the run |
| `VIDEO_GEN_IDLE_STOP_MINUTES` | `10` | Stops an hourly machine soon after the last clip |
| `VIDEO_GEN_POD_LEASE_MINUTES` | `30` | RunPod's own stop time for a pod the app manages, moved forward while it's used; longer than a typical wait in the queue, short enough to limit the cost if the app goes away |
| `VIDEO_GEN_SERVERLESS_IDLE_S` | `5` | RunPod Serverless's default idle timeout; billed after each clip |

Raise them in `backend/.env` once you've seen what a few videos cost. The GPU spend also counts
toward the global daily and monthly budgets, and nothing is sent at all unless
`CREATOR_OS_ALLOW_PAID_CALLS=true`.

## Setup

### 1. Build the worker image

```
cd gpu-worker
docker build -t <your-registry>/creator-os-video-worker:latest .
docker push <your-registry>/creator-os-video-worker:latest
```

See `gpu-worker/README.md` for the worker's settings (`ALLOWED_MODELS`, `CPU_OFFLOAD`, …).

### 2a. Pay-per-second: RunPod Serverless

1. In RunPod, create a Serverless endpoint from your image, with a GPU that fits the profile
   (24 GB for `fast`/`standard`, 80 GB for `high`), `MODE=serverless`, and a network volume
   mounted at `/root/.cache/huggingface` so the model downloads once.
2. In `backend/.env`:
   ```
   CREATOR_OS_VIDEO_GEN_PROVIDER=runpod_serverless
   CREATOR_OS_RUNPOD_ENDPOINT_ID=<endpoint id>
   CREATOR_OS_VIDEO_GEN_USD_PER_HOUR=<the endpoint's price per GPU hour>
   ```
3. Add the RunPod API key in Settings (stored encrypted) or as `CREATOR_OS_RUNPOD_API_KEY` in `.env`.

### 2b. Hourly machine (`http_worker`)

1. Start a GPU machine from the image with `MODE=http`, port 8000 exposed over HTTPS, and
   `WORKER_TOKEN` set to a long random string.
2. In `backend/.env`:
   ```
   CREATOR_OS_VIDEO_GEN_PROVIDER=http_worker
   CREATOR_OS_VIDEO_WORKER_URL=https://<pod-id>-8000.proxy.runpod.net
   CREATOR_OS_VIDEO_GEN_USD_PER_HOUR=<the machine's hourly price>
   CREATOR_OS_VIDEO_GEN_MAX_PARALLEL_JOBS=1
   # optional, RunPod Pods only: the app starts the pod when a run needs it and stops it when idle
   CREATOR_OS_RUNPOD_POD_ID=<pod id>
   ```
3. Add the same token as "GPU worker token" in Settings (or `CREATOR_OS_VIDEO_WORKER_TOKEN`), and
   the RunPod API key if you set a pod id.

With a pod id, the app also manages RunPod's own stop time, as a backstop for when the app isn't
there to stop the pod (a crash, a shutdown, a lost connection). It starts the pod with a stop time
`VIDEO_GEN_POD_LEASE_MINUTES` (30) ahead and moves it forward whenever less than half of that is
left while the pod is in use: on every pass of a run, and from the poller while a run has clips on
the pod but is queued behind other runs. So a run that starts on a pod that is already on isn't
stopped partway through, and a pod the app has lost track of stops by itself within 30 minutes.
A paused run doesn't keep the pod on. If you started the pod yourself, the app gives it a stop
time the first time it uses it. Don't lock the pod in RunPod: a locked pod ignores its stop time
and rejects a new one. Stopping a pod wipes its container disk, so mount a volume at
`/root/.cache/huggingface` or the model downloads again (and is billed again) after each start.

With a pod id, the caps count the pod's running time (see "How spending is counted"). Without
one, start and stop the machine yourself: an idle machine keeps costing money, and the caps can
only count clip time, so the real bill is higher.

### 3. Allow paid calls and check

```
CREATOR_OS_ALLOW_PAID_CALLS=true
CREATOR_OS_DAILY_BUDGET_USD=10
CREATOR_OS_MONTHLY_BUDGET_USD=50
```

Restart the server, open Settings → AI video and press **Check connection**. It asks the
provider whether it's up; it doesn't start a machine or run a job.

### Trying it for free first

`CREATOR_OS_VIDEO_GEN_PROVIDER=mock` uses the stand-in GPU: it makes ffmpeg test-pattern clips
locally at $0, so you can see the whole flow, the fallbacks and the approval screen.
`CREATOR_OS_VIDEO_GEN_MOCK_FAIL=storm,flood` makes clips whose prompt contains those words fail.

## Using it

- **Dashboard:** Command → Visuals → "AI video clips on a rented GPU", then pick a quality
  profile and what each clip starts from. The estimate shows after you start.
- **API:** `POST /api/runs` with `{"visuals": "ai_video", "video_profile": "fast", "video_start_from": "auto"}`.
  `GET /api/video-gen` shows the provider, profiles, limits and this month's GPU spend;
  `POST /api/video-gen/test` checks the connection.
- **MCP:** `start_video(topic_title=..., visuals="ai_video", video_profile="standard")`.

While clips are being made the run shows **awaiting GPU**. Other runs keep going in the meantime.
Pause and cancel work as usual.

## Limitations

- Not run on a real GPU yet (see the status note at the top).
- Clips are about 5 seconds; longer scenes use up to three clips, then slow-motion or a loop.
- Models know nothing about the specific event in your script; footage is illustrative, not archival.
- Only RunPod (serverless, and pod start/stop) has a built-in adapter. Other hosts work through `http_worker`.
- Serverless results are kept by RunPod for 30 minutes; if the app is down longer than that, those clips are lost and fall back.
- Clip output is returned inline (base64), which suits ~5 s 720p clips. Larger outputs need the worker changed to upload to storage and return `video_url`.
