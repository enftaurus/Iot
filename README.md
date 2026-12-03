# Computer Networks Lab

Each `setNN_*` folder is **standalone**: it has its own code, `README.md`, `commands.md` and `viva.md`, and it does not depend on any other folder.

| Set | Folder |
|---|---|
| 1 | `set01_bit_stuffing` |
| 2 | `set02_byte_stuffing` |
| 3 | `set03_crc16` |
| 4 | `set04_sliding_window` |
| 5 | `set05_dijkstra` |
| 6 | `set06_distance_vector` |
| 7 | `set07_tcp_iterative_echo` |
| 8 | `set08_tcp_concurrent_echo` |
| 9 | `set09_udp_iterative_echo` |
| 10 | `set10_udp_concurrent_echo` |

## Get only one set
Replace `set05_dijkstra` with your set's folder:
```
git clone --depth 1 --filter=blob:none --sparse https://github.com/enftaurus/Iot.git
cd Iot
git sparse-checkout set set05_dijkstra
cd set05_dijkstra
```
