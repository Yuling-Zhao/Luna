# Slurm Jobs

Sources:

- https://doku.lrz.de/linux-cluster-10745672.html

Use local corpus search for partition names, serial versus parallel examples, interactive job syntax, large-memory job guidance, and Slurm command examples.

Key points:

- Computations should run through Slurm jobs, not directly on login nodes.
- The Linux Cluster tree contains separate pages for serial, parallel, interactive, large-memory, and Slurm command examples.
- Interactive work belongs on interactive partitions, not on public login nodes.
- Serial jobs use one CPU core or very small parallel setups.
- Parallel jobs use the CoolMUC-4 parallel partitions described by LRZ.
- Resource selection should follow LRZ guidance for runtime, memory, and I/O needs.
