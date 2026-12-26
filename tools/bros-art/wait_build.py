import json
import os
import sys
import time
from urllib.request import Request, urlopen

url = f"https://api.github.com/repos/{os.environ['GITHUB_REPOSITORY']}/actions/runs/{sys.argv[1]}"
for attempt in range(150):
    request = Request(url, headers={"Authorization": "Bearer " + os.environ["GH_TOKEN"], "Accept": "application/vnd.github+json"})
    with urlopen(request, timeout=30) as response:
        run = json.load(response)
    print(run["status"], run["conclusion"], flush=True)
    if run["status"] == "completed":
        sys.exit(0 if run["conclusion"] == "success" else 1)
    time.sleep(30)
raise TimeoutError("Base core build did not finish")
