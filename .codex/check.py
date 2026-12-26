import json
import subprocess
import sys

if (
    not json.load(sys.stdin).get("stop_hook_active")
    and subprocess.check_output(["git", "status", "--porcelain"])
    and subprocess.call(["nix", "develop", "-c", "just", "check"], stdout=sys.stderr)
):
    print("Fast checks failed. Fix and rerun just check.", file=sys.stderr)
    sys.exit(2)
