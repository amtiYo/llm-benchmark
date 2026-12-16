# Testing Breaker

Run one script at a time from the project root. All tests launch the same native module through `run.sh` with `-nosound`. They exit automatically and write logs and captures into this directory. The regular launcher enables none of the test paths.

| Command | Coverage |
| --- | --- |
| `bash QA/tour.sh` | Captures 13 views around island 87451. This is a visual regression test. It moves the camera and actors to check composition, the map, the vehicles, a building collapse, the harbor and the results screen. |
| `bash QA/verify.sh` | Runs the 20 checks on island 45217. Checks the audio bank in memory, navigation, input, airborne states, equipment, healing, vehicles, ground deformation, building damage, throwables and the last-survivor condition. |
| `bash QA/round.sh` | Uses a fresh island and normal enemy deployment and damage. Sends input to jump, steer and descend. After elimination, checks the results, switches to spectator view, requests a rematch and checks that the new island starts with 36 survivors. |
| `bash QA/perf.sh` | Uses the normal game clock and the default resolution on island 30315. Measures wall time between game ticks from the initial transport flight through 4,000 frames or 56 seconds. It never requests screenshots. See `timing.log` for the summary and any frames over 33.34 ms. |

The controls and round tests use an accelerated 50 ms simulation step. Their timings include synchronous image capture and are unsuitable for performance comparisons. The controls test delays enemy deployment for the isolated vehicle checks, repositions the player between checks and protects the player while the bots play out the endgame. The round test leaves the player vulnerable throughout.

The frame-time test records the intervals observed by game code. It does not measure monitor refresh, input latency or initial engine startup. The audio check renders into a temporary buffer and verifies both nonzero output and a subsequent fade to silence without sending sound to an output device.

## Local test record

The test Mac reported an Apple M1 Pro and 16 GB of unified memory. The game used Unreal Engine 5.9.0, Metal SM5 and a 1440 × 900 viewport at 100% render scale. Audio output was disabled in every run.

- The controls suite passed all 20 checks. One survivor remained on island 45217.
- With regular damage and deployment, the player placed 27th on island 30315. The test switched to observation, restarted, and confirmed a new flight on island 30850.
- The real-time run measured 3,999 intervals in 37.65 seconds on island 30315. It covered the transport, descent and early ground play. Average throughput was 106.2 FPS. Median frame time was 9.35 ms, the 95th percentile was 10.74 ms and the 99th percentile was 11.48 ms. Two intervals exceeded 33.34 ms, both during the first second, with a maximum of 89.36 ms.

The performance sample used a warm shader cache. It does not cover every island, the full endgame, audio hardware or the initial shader build.
