"""대화 12개를 LLM에 넣어 JSON 칸을 받는다 (12/4).

사용
  python -I -X utf8 run_models.py qwen          # 로컬 Ollama qwen2.5:7b, 온도 0
  python -I -X utf8 run_models.py gpt [effort]   # Codex CLI gpt-6.2-astra, --output-schema
출력: out/<모델>/dXX.json, 걸린 시간은 out/<모델>/_time.json
"""
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cases import CASES  # noqa: E402
from prompt import SCHEMA, build  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def run_qwen(c, outdir):
    body = {"model": "qwen2.5:7b", "stream": False, "format": SCHEMA,
            "options": {"temperature": 0, "num_ctx": 8192},
            "messages": [{"role": "user", "content": build(c)}]}
    req = urllib.request.Request("http://localhost:11434/api/chat", data=json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        d = json.loads(r.read().decode("utf-8"))
    txt = d["message"]["content"]
    open(os.path.join(outdir, c["id"] + ".json"), "w", encoding="utf-8").write(txt)


def run_gpt(c, outdir, effort):
    pdir = os.path.join(HERE, "prompts")
    os.makedirs(pdir, exist_ok=True)
    pf = os.path.join(pdir, c["id"] + ".txt")
    open(pf, "w", encoding="utf-8").write(build(c))
    of = os.path.join(outdir, c["id"] + ".json")
    log = open(os.path.join(outdir, c["id"] + "_log.txt"), "w", encoding="utf-8")
    with open(pf, encoding="utf-8") as fin:
        subprocess.run([shutil.which("codex") or "codex", "exec", "-m", "gpt-6.2-astra", "-c", f"model_reasoning_effort={effort}",
                        "--sandbox", "read-only", "--skip-git-repo-check",
                        "--output-schema", os.path.join(HERE, "schema.json"), "-o", of, "-"],
                       stdin=fin, stdout=log, stderr=subprocess.STDOUT, cwd=pdir, timeout=1800)


def main():
    which = sys.argv[1]
    effort = sys.argv[2] if len(sys.argv) > 2 else "max"
    name = "qwen2.5-7b" if which == "qwen" else f"gpt-6.2-astra-{effort}"
    outdir = os.path.join(HERE, "out", name)
    os.makedirs(outdir, exist_ok=True)
    json.dump(SCHEMA, open(os.path.join(HERE, "schema.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    times = {}

    def one(c):
        t = time.time()
        try:
            run_qwen(c, outdir) if which == "qwen" else run_gpt(c, outdir, effort)
            times[c["id"]] = round(time.time() - t, 1)
            print(c["id"], "ok", times[c["id"]], "s", flush=True)
        except Exception as e:  # 실패도 기록
            times[c["id"]] = f"실패: {e}"
            print(c["id"], "fail", e, flush=True)

    if which == "qwen":
        for c in CASES:
            one(c)
    else:
        with ThreadPoolExecutor(4) as ex:
            list(ex.map(one, CASES))
    json.dump(times, open(os.path.join(outdir, "_time.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
