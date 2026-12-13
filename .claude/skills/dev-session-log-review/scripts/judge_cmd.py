"""SwearBench의 --judge command 로 쓰는 판정기.

SwearBench를 가짜 홈에서 돌리면 claude CLI가 로그인 정보를 못 찾는다.
이 스크립트는 표준 입력으로 받은 판정 요청을, 진짜 홈(SWB_REAL_HOME)으로 돌려놓은
claude -p 에 넘기고 답을 그대로 표준 출력에 쓴다.
판정만 하면 되므로 도구를 모두 끄고(--tools ""), 저장소가 아닌 빈 임시 폴더에서 부른다.
"""

import os
import shutil
import subprocess
import sys
import tempfile

real = os.environ.get("SWB_REAL_HOME")
if not real:
    sys.exit("SWB_REAL_HOME 이 없음")
env = dict(os.environ, HOME=real, USERPROFILE=real)
exe = shutil.which("claude", path=env.get("PATH"))
if not exe:
    sys.exit("claude CLI를 찾지 못함")
prompt = sys.stdin.buffer.read()
with tempfile.TemporaryDirectory(prefix="judge-", ignore_cleanup_errors=True) as work:
    r = subprocess.run(
        [exe, "-p", "--tools", ""], input=prompt, capture_output=True, env=env, cwd=work
    )
sys.stderr.buffer.write(r.stderr)
sys.stdout.buffer.write(r.stdout)
sys.exit(r.returncode)
