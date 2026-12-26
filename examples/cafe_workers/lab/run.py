"""Досліди з воркером. Запуск із теки cafe_workers: docker compose build && python lab/run.py"""
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor

LAB = pathlib.Path(__file__).parent.resolve()
FAST = {"broker_transport_options": {"visibility_timeout": 5, "unacked_restore_interval": 1, "unacked_restore_throttle": 1}}
EARLY = {"task_acks_late": False, "task_retry_on_worker_lost": False}
LATE = {"task_acks_late": True, "task_retry_on_worker_lost": False}
KILL_POOL = """
import os, signal
for pid in filter(str.isdigit, os.listdir('/proc')):
    try: parent = open(f'/proc/{pid}/stat').read().rsplit(')', 1)[1].split()[1]
    except OSError: continue
    if parent == '1' and b'celery' in open(f'/proc/{pid}/cmdline', 'rb').read(): os.kill(int(pid), signal.SIGKILL)
"""


class Stack:
    def __init__(self, name, conf=None, workers=1, remap=False):
        self.name, self.out, self.n = name, [], workers
        env = {"DATABASE_URL": "postgresql://cafe:cafe@db/cafe", "REDIS_URL": "redis://redis:6379/0",
               "LAB": json.dumps(conf or {})} | ({"REMAP_SIGTERM": "SIGQUIT"} if remap else {})
        base = {"image": "cafe-workers:dev", "environment": env, "volumes": [f"{LAB}:/srv/lab:ro"], "mem_limit": "256m"}
        services = {
            "db": {"image": "postgres:18-alpine", "mem_limit": "128m",
                   "environment": {"POSTGRES_USER": "cafe", "POSTGRES_PASSWORD": "cafe", "POSTGRES_DB": "cafe"},
                   "healthcheck": {"test": ["CMD-SHELL", "psql -U cafe -c 'select 1'"], "interval": "1s", "retries": 40}},
            "redis": {"image": "redis:8-alpine", "mem_limit": "64m"},
            "api": base | {"command": ["uvicorn", "lab.tasks:api", "--host", "0.0.0.0"]}}
        for i in range(1, workers + 1):
            services[f"w{i}"] = base | {"hostname": f"w{i}", "command": ["celery", "-A", "lab.tasks", "worker", "-c", "1", "-l", "warning"]}
        self.file = pathlib.Path(tempfile.mkdtemp()) / "compose.json"
        self.file.write_text(json.dumps({"name": f"cafe-lab-{name}", "services": services}))

    def dc(self, *args):
        done = subprocess.run(["docker", "compose", "-f", str(self.file), *args], capture_output=True, text=True)
        return (done.stdout + (done.stderr if done.returncode else "")).strip()

    def py(self, service, code):
        return self.dc("exec", "-T", service, "python", "-c", code)

    def __enter__(self):
        self.dc("up", "-d", "--wait", "db", "redis")
        self.dc("run", "--rm", "-T", "api", "python", "-c", "from lab.tasks import *; db = connect(); db.execute(SCHEMA); db.commit()")
        self.dc("up", "-d", "api", *[f"w{i}" for i in range(1, self.n + 1)])
        time.sleep(6)
        return self

    def __exit__(self, *_):
        self.dc("down", "-v", "-t", "0")

    def send(self, call):
        self.py("api", f"from lab.tasks import *; {call}")

    def say(self, *text):
        self.out.append(" ".join(map(str, text)))

    def state(self, table="bonus_naive"):
        rows = self.dc("exec", "-T", "db", "psql", "-U", "cafe", "-Atc", f"SELECT count(*) FROM {table}")
        queue = self.dc("exec", "-T", "redis", "redis-cli", "LLEN", "celery")
        unacked = self.dc("exec", "-T", "redis", "redis-cli", "HLEN", "unacked")
        return f"bonuses in db: {rows}, queued: {queue}, unacked: {unacked}"

    def logs(self, *services):
        lines = self.dc("logs", "--no-log-prefix", *services).splitlines()
        return "\n".join(sorted(line for line in lines if "start" in line or "done" in line))


def twice(task):
    with Stack(f"twice-{task}", LATE | FAST, workers=2) as s:
        s.send(f"{task}.delay('A-17', 8)")
        time.sleep(17)
        s.say(f"== task 8 s, visibility_timeout 5 s, {task}\n" + s.logs("w1", "w2"), "\n" + s.state(f"bonus_{task}"))
        return s.out


def pool(name, conf):
    with Stack(f"pool-{name}", conf) as s:
        s.send("naive.delay('A-17', 6)")
        time.sleep(1)
        s.py("w1", KILL_POOL)
        time.sleep(11)
        s.say(f"== pool process killed, {name}\n" + s.logs("w1"), "\n" + s.state())
        return s.out


def container(name, conf):
    with Stack(f"container-{name}", conf) as s:
        s.send("naive.delay('A-17', 6)")
        time.sleep(1)
        s.dc("kill", "w1")
        s.dc("start", "w1")
        time.sleep(13)
        s.say(f"== container killed, {name}\n" + s.logs("w1"), "\n" + s.state())
        return s.out


def stop(name, conf, grace, remap=False):
    with Stack(f"stop-{name}", conf, remap=remap) as s:
        s.send("naive.delay('A-17', 10)")
        started = time.monotonic()
        s.dc("stop", "-t", str(grace), "w1")
        took = time.monotonic() - started
        code = s.dc("ps", "-a", "w1", "--format", "{{.ExitCode}}")
        s.say(f"== stop -t {grace}, {name}: took {took:.0f} s, exit code {code}\n" + s.state())
        return s.out


def poison(name, conf):
    with Stack(f"poison-{name}", conf) as s:
        s.send("poison.delay()")
        time.sleep(15)
        s.say(f"== poison task, {name}: starts in 15 s:", s.logs("w1").count("start"), "\n" + s.state())
        return s.out


def background():
    with Stack("background") as s:
        s.say("== BackgroundTasks, task 15 s, docker stop with the default 10 s")
        s.say(s.py("api", "import urllib.request as u; print('response', u.urlopen(u.Request('http://localhost:8000/bonus/A-17', method='POST')).status)"))
        s.dc("stop", "api")
        s.dc("start", "api")
        time.sleep(3)
        s.say(s.logs("api"), "\n" + s.state())
        return s.out


REJECT = LATE | {"task_reject_on_worker_lost": True}
RETRY = {"task_acks_late": True, "task_retry_on_worker_lost": True}
RUNS = {
    "twice-naive": lambda: twice("naive"), "twice-once": lambda: twice("once"),
    "pool-early": lambda: pool("early", EARLY), "pool-late": lambda: pool("late", LATE), "pool-retry": lambda: pool("retry", RETRY),
    "container-early": lambda: container("early", EARLY), "container-late": lambda: container("late", LATE),
    "stop-early": lambda: stop("early", EARLY, 3), "stop-late": lambda: stop("late", LATE, 3), "stop-late-20": lambda: stop("late-20", LATE, 20),
    "stop-soft": lambda: stop("soft", LATE | {"worker_soft_shutdown_timeout": 3}, 8, remap=True),
    "poison-reject": lambda: poison("reject", REJECT), "poison-retry": lambda: poison("retry", RETRY),
    "background": background,
}

if __name__ == "__main__":
    names = sys.argv[1:] or list(RUNS)
    with ThreadPoolExecutor(int(os.environ.get("JOBS", "5"))) as pool_:
        for lines in pool_.map(lambda name: RUNS[name](), names):
            print("\n".join(lines) + "\n", flush=True)
