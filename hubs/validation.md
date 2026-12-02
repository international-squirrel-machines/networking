# Ethernet hub validation

This host-only checker evaluates recordings for the four-port 10BASE-T half-duplex hub. The examples are synthetic and establish no hardware result or comparison.

1. Record the device and profile identifier. Record link partners, cabling, traffic configuration, and test equipment alongside the JSON. Test at least three trials per performance and LED case.
2. Send one fixed-size Ethernet frame stream with all ports linked. Enter the frame length including FCS, the transmit and receive counts for one receiving port, and the duration in seconds. The checker adds 8 bytes of preamble and start delimiter plus 12 bytes of interframe gap. It requires zero frame loss and wire-equivalent receive rate within 1% of 10 Mb/s on each trial. Do not sum duplicates observed on several ports.
3. With all ports active, enter each trial's worst port-pair p99 repeat delay in microseconds and loaded power at the wall in watts. Measure delay from the first input bit to the first output bit. Every recorded p99 must be below 5 µs and every loaded reading below 3 W.
4. Use two senders and induce competing transmissions. Record aggregate successfully delivered Ethernet frame bits divided by duration as frame goodput in Mb/s, without counting duplicates. Record whether senders resumed delivery after collisions. This summary has no separate numeric goodput gate.
5. With at least two independent 10BASE-T peer implementations, check link, bidirectional frame exchange, and collision recovery on every hub port. Record each result as a boolean. Time diagnosis of a disconnected port and sustained collisions from the documented LEDs. Each trial must finish in under 30 seconds.

Run from the repository root with Python 3.

```sh
python3 networking/hubs/check_results.py networking/hubs/synthetic-pass.json
python3 networking/hubs/check_results.py networking/hubs/synthetic-fail.json
```

Exit 0 means the targets are met, exit 1 means a target was missed, and exit 2 means the input is invalid. Replace the synthetic values with collected results and set `synthetic` to false before evaluating a hardware capture. Select a separately verified legacy repeater when planning relative comparisons.
