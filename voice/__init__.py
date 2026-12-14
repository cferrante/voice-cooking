"""The voice agent: the cooking session spoken and heard in a browser (step 002).

Each outside library sits behind one module (decision 017); `control` uses the standard library
only, so start, stop and status load no web server, framework or model.
"""

import os

# onnxruntime, under Silero VAD and Piper, sends telemetry over the internet from its import
# unless this is set first; it is set outright, so the environment can't turn it back on
# (decision 021). Every voice module is imported after this line.
os.environ["ORT_DISABLE_TELEMETRY"] = "1"
