# Set 10 - starts 3 clients at once to show concurrency in one command.
# Start server.py first, then:  python3 demo.py
import subprocess
import sys

procs = [subprocess.Popen([sys.executable, "client.py", "Client%d" % i])
         for i in range(1, 4)]
for p in procs:
    p.wait()
