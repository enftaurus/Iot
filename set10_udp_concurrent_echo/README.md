# Set 10 - Concurrent Echo Server (UDP)

Everything for this set is in this folder. It needs only Python 3, with no extra libraries.

| File | Contents |
|---|---|
| `server.py`, `client.py`, `demo.py` | Program for part (a); inputs are hardcoded at the top of the file |
| `commands.md` | How to run, real output, and part (b) commands with expected output and explanations |
| `viva.md` | Viva questions: this set's topic first, then the full CN syllabus |

## Run
```
python3 server.py           # terminal 1
python3 client.py Client1   # terminal 2
python3 client.py Client2   # terminal 3
# or: python3 demo.py       (starts 3 clients at once)
```
For two machines, add the server's IP at the end of the client command.
