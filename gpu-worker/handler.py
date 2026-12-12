"""RunPod Serverless entry point: one clip per job. UNTESTED ON A GPU.

The app calls /run with {"input": <clip spec>} and reads {"video_b64": ...} from the job output.
An input that can never work comes back as {"error": "bad input: ..."} so the app does not retry it."""
import runpod

from generate import BadInput, generate


def handler(job):
    try:
        return generate(job["input"])
    except BadInput as e:
        return {"error": f"bad input: {e}"}


if __name__ == "__main__":
    runpod.serverless.start({"handler": handler})
