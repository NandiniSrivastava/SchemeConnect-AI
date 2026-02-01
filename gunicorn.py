"""
Gunicorn configuration for Indian Government Welfare Schemes Portal.
Usage: gunicorn -c gunicorn.py app:app
"""
import os
import multiprocessing

# Server socket
bind = "0.0.0.0:8000"
backlog = 2048

# Worker processes
workers = multiprocessing.cpu_count() * 2 + 1
worker_class = "sync"
worker_connections = 1000
worker_tmp_dir = "/dev/shm"  # use RAM disk on Linux if available
max_requests = 1000
max_requests_jitter = 50
timeout = 120
keepalive = 2

# Process naming
proc_name = "indian-gov-schemes"

# Logging
accesslog = "-"
errorlog = "-"
loglevel = "info"
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s" %(D)s'

# Server mechanics
daemon = False
pidfile = None
umask = 0
user = None
group = None
tmp_upload_dir = None

# SSL (uncomment and set paths if using HTTPS directly with Gunicorn)
# keyfile = None
# certfile = None

def on_starting(server):
    """Called just before the master process is initialized."""
    pass

def when_ready(server):
    """Called just after the server is started."""
    server.log.info("Indian Government Welfare Schemes Portal is ready. Bound to %s", bind)

def worker_int(worker):
    """Called when a worker receives SIGINT or SIGQUIT."""
    worker.log.info("Worker received SIGINT/SIGQUIT")

def pre_fork(server, worker):
    """Called just before a worker is forked."""
    pass

def post_fork(server, worker):
    """Called just after a worker has been forked."""
    server.log.info("Worker spawned (pid: %s)", worker.pid)

def pre_exec(server):
    """Called just before a new master process is forked."""
    server.log.info("Forked child, re-executing.")

def when_worker_abort(worker):
    """Called when a worker receives SIGABRT."""
    worker.log.info("Worker received SIGABRT")
