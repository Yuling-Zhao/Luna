# Policies

Sources:

- https://doku.lrz.de/access-and-login-to-the-linux-cluster-10745974.html
- https://doku.lrz.de/linux-cluster-10745672.html

Use local corpus search for login-node limits, job policies, account sharing, password rules, firewall behavior, and any statement that could affect compliance.

Key points:

- LRZ user accounts are personalized and must not be shared.
- Login nodes are for interactive access and preparation, not heavy computation.
- Cron and at commands are not allowed on the LRZ cluster; use Slurm batch jobs.
- Direct X11 connections via `xhost` or `xauth` are prohibited; use SSH tunneling.
- Batch nodes are not routed to the outside world by default.
- LRZ recommends against using the Linux Cluster for mail purposes except scheduler mail.
- Password and shell changes should use the LRZ IDM web portal, not cluster-local commands.
