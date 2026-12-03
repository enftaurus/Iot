# Set 10 - Concurrent Echo Server (UDP)

Everything for this set is in this folder. It needs only Python 3, with no extra libraries.

| File | Contents |
|---|---|
| `server.py`, `client.py` | Program for part (a); type messages in each client, `exit` to quit |
| `commands.md` | How to run, real output, and part (b) commands with expected output and explanations |
| `viva.md` | Viva questions: this set's topic first, then the full CN syllabus |

## Run
```
python3 server.py           # terminal 1
python3 client.py           # terminal 2
python3 client.py           # terminal 3 (at the same time)
```
For two machines, add the server's IP at the end of the client command.
