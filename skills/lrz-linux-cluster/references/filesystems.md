# Filesystems

Sources:

- https://doku.lrz.de/linux-cluster-10745672.html
- https://doku.lrz.de/access-and-login-to-the-linux-cluster-10745974.html

Use local corpus search for filesystem names, quotas, persistence, I/O policy, and current Linux Cluster storage guidance.

Key points:

- After login, users start in HOME.
- HOME is available uniformly across cluster nodes.
- The Linux Cluster documentation tree includes a dedicated File Systems and IO page.
- Choose storage according to persistence, performance, and I/O requirements described by LRZ.
- For large or temporary compute outputs, search the corpus before recommending a specific filesystem.
- Do not invent quota, purge, or backup behavior without source evidence.
