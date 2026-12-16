"""Non-interactive lookup for the organization tracker only."""
import os
import subprocess
import tempfile

from protocol import require

REPO = "ascend-feature-tracking/adaptation-tracker"


def from_manager():
    # Run outside the checkout and restrict helper selection to Git Credential Manager.
    env = {k: v for k, v in os.environ.items()
           if not k.upper().startswith(("GIT_", "GCM_", "ADAPTATION_TRACKING_"))}
    env.update(GIT_TERMINAL_PROMPT="0", GCM_INTERACTIVE="never", GIT_ASKPASS="")
    try:
        result = subprocess.run(
            ["git", "-c", "credential.helper=", "-c", "credential.helper=manager",
             "-c", "credential.interactive=false", "credential", "fill"],
            input=f"protocol=https\nhost=github.com\npath={REPO}.git\n\n".encode("ascii"),
            cwd=tempfile.gettempdir(), env=env, capture_output=True, check=True, timeout=15)
        for line in result.stdout.splitlines():
            key, _, value = line.partition(b"=")
            if key == b"password" and value and value.isascii() and not value.isspace():
                return value.decode("ascii")
    except (OSError, subprocess.SubprocessError):
        pass
    return None


def resolve(*fallback_names):
    token = from_manager()
    for name in fallback_names:
        if token:
            break
        token = os.environ.get(name)
    require(token, "未找到可用凭证，请检查 Git 凭证管理器或适配追踪环境变量")
    return token
