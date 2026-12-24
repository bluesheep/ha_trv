# ha_trv

Self-designed motorised radiator valves for Home Assistant: a small motor head
on the valve, and a wall box holding the electronics, battery and room sensor.

**Status:** design stage. Nothing has been built or measured yet.
**Next step:** the radio and valve tests in [docs/bench-tests.md](docs/bench-tests.md).

| Document | Contents |
|---|---|
| [docs/design.md](docs/design.md) | Requirements, architecture, how each part works |
| [docs/decisions.md](docs/decisions.md) | What was decided, why, and what is still open |
| [docs/bench-tests.md](docs/bench-tests.md) | Tests to pass before CAD or PCB work |
| [docs/shopping-list.md](docs/shopping-list.md) | Parts for one prototype |
| [docs/costs.md](docs/costs.md) | What it costs, for one radiator and for eight |
| [hardware/wall-box](hardware/wall-box/README.md) | Circuit board for the wall box, with files to order it or etch it |
| [firmware/radio-test.yaml](firmware/radio-test.yaml) | ESPHome config for the Thread test |
| [docs/log.md](docs/log.md) | Session-by-session progress |
| [tools/sizing.py](tools/sizing.py) | Torque, energy and battery-life estimates |

This repository is public. Keep Wi-Fi credentials, API keys, Thread datasets,
addresses and household schedules out of it.
