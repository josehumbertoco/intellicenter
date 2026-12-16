# Pentair IntelliCenter for Home Assistant

[![GitHub Release][releases-shield]][releases]
[![License][license-shield]](LICENSE)
[![Tests][tests-shield]][tests]

A Home Assistant custom integration for Pentair IntelliCenter pool controllers.
It talks to the IntelliCenter directly over your local network and receives
changes as they happen ("local push"), with no cloud service and no polling.

This is a maintained fork of [dwradcliffe/intellicenter][upstream], itself
derived from Jean-Luc Vaillant's original [jlvaillant/intellicenter][original].
The fork concentrates on bug fixes, connection robustness and keeping up with
Home Assistant API changes rather than on new features. See
[CHANGELOG.md](CHANGELOG.md) for what changed.

## Requirements

- Home Assistant **2026.11 or later** (from release 2.2.0). On older Home
  Assistant versions, use release 2.1.1.
- An IntelliCenter reachable from Home Assistant on your local network
  (TCP port 6681). The integration works regardless of the IntelliCenter's
  security setting.

## Installation

### From the Marketplace (recommended)

1. In Home Assistant, go to **Settings** > **Marketplace**.
2. Select **Add from link** (upper-right corner), enter
   `https://github.com/josehumbertoco/intellicenter`, and select **Add**. If
   asked for a type, choose **Integration**.
3. Open **Pentair IntelliCenter** in the list and select **Install**.
4. Restart Home Assistant.

If you were using HACS before upgrading to 2026.11, an existing installation of
this repository is migrated to the Marketplace automatically.

### Manually

Copy `custom_components/intellicenter` from this repository into the
`custom_components` folder of your Home Assistant configuration directory, then
restart Home Assistant.

### Setup

The IntelliCenter is normally discovered automatically (Zeroconf) and shows up
under **Settings** > **Devices & services**. If it does not, select
**Add Integration**, search for **Pentair IntelliCenter** and enter the
controller's IP address.

## Entities

For each **body of water** (pool, spa):

- a switch to turn the body on and off
- a *last temp* sensor and a *desired temp* sensor
- a water heater entity, when at least one heater serves that body:
  - pick a heater from the operation list to enable it, or `off` to disable heating
  - its state is `off` (no heater selected), `idle` (heater selected but not
    running) or `on` (heater running)
  - `turn_on` re-selects the last heater used, which is remembered across restarts

Equipment:

- **Heaters** — a binary sensor per heater, on while it is heating any body
- **Pumps** — a binary sensor per pump, plus power, RPM and GPM sensors when the
  pump reports them. Power is rounded to the nearest 25 W to limit state churn;
  RPM or GPM can fluctuate constantly depending on the pump's settings
- **Lights and light shows** — a light entity each. Color effects are offered for
  IntelliBrite, MagicStream and GloBrite lights, and for shows whose lights all
  support them
- **Featured circuits** and **circuit groups** — a switch each (for example
  *Cleaner* or *Spa Blower*)
- **Covers** — a cover entity each. Open/closed takes the cover's *normally on*
  setting into account
- **IntelliChlor** — a salt level sensor, a *Superchlorinate* switch, and an
  output percentage number for each body the unit is configured for
- **IntelliChem** — pH, ORP, water quality, pH tank level and ORP tank level
  sensors, for whichever the unit reports
- **Temperature sensors** — one per sensor in the system (air, water, solar). A
  solar sensor can appear even on systems without solar heating
- **Freeze protection** — a binary sensor on while freeze protection is active

System:

- a *Vacation mode* switch (disabled by default)
- a binary sensor per **schedule**, on while the schedule is running (disabled by
  default — enable them from the entity settings). A schedule the system reports
  no state for shows as `unknown`, not `off`

Temperatures are reported in the unit configured on the IntelliCenter (metric or
English) and converted by Home Assistant to your unit system.

## Connection handling

The integration keeps a single TCP connection open to the IntelliCenter.

- Whenever the connection has been silent for 30 seconds, it sends a small
  request to confirm the system is still there, and reconnects if no answer
  arrives within a further 30 seconds. Anything received counts, so a busy
  system is never probed. This catches connections that die without the socket
  noticing (a controller reboot, a Wi-Fi drop, a router expiring an idle NAT
  entry), which would otherwise leave the integration showing values that never
  change again.
- On disconnection, entities become unavailable and reconnection is retried
  with an exponential backoff starting at 30 seconds and capped at 5 minutes.
- When the connection returns, entities are re-bound to their pool objects and
  refreshed.
- The timings are `KEEPALIVE_INTERVAL`, `KEEPALIVE_TIMEOUT` and
  `MAX_TIME_BETWEEN_RECONNECTS` in
  `custom_components/intellicenter/pyintellicenter/controller.py`. Raise the
  timeout if a slow or busy system causes spurious reconnections (logged as
  `no answer from <host> ...`).

## Troubleshooting

Enable debug logging for the integration and its protocol layer:

```yaml
logger:
  default: warning
  logs:
    custom_components.intellicenter: debug
    custom_components.intellicenter.pyintellicenter: debug
```

The integration supports Home Assistant's **Download diagnostics**, which dumps
every pool object it tracks with its current attributes — the quickest way to
see what the system actually reports for an entity that looks wrong.

IntelliCenter reports an attribute it has no value for by echoing the
attribute's name as its value (`"ACT": "ACT"`). The integration discards those,
so such an attribute shows as unknown rather than as a state.

## Limitations

- Schedules are read-only: the integration reports whether each one is running
  but does not create or edit them.
- Switching the IntelliCenter between metric and English while the integration
  is running can leave some values wrong until it is reloaded. Reload the
  integration after any significant change to the pool configuration.
- Real-hardware testing covers the maintainer's own installation. Other
  configurations are covered by the testbench's simulated controller, which
  cannot reproduce every firmware quirk, so reports from other setups are very
  welcome.

## Reporting issues

Open an issue at
[josehumbertoco/intellicenter/issues](https://github.com/josehumbertoco/intellicenter/issues),
ideally with the diagnostics download and a debug log of the problem.

## Development

The testbench needs nothing installed, not even Home Assistant:

```bash
python3 tests/run.py          # whole testbench
python3 tests/run.py -v       # name every check
python3 tests/run.py protocol # only modules matching "protocol"
```

It drives the integration against stand-ins for the Home Assistant APIs and a
fake IntelliCenter that speaks the real wire protocol over a real socket. CI
runs it on Python 3.12 and 3.13, along with `hassfest`. See
[tests/README.md](tests/README.md), and [CLAUDE.md](CLAUDE.md) for an overview
of the architecture and the protocol quirks worth knowing before changing
anything.

## Credits and license

Originally written by Jean-Luc Vaillant and later maintained by David
Radcliffe, with contributions from the community; see the git history for
everyone involved.

Licensed under the [GNU General Public License v3.0](LICENSE).

[original]: https://github.com/jlvaillant/intellicenter
[upstream]: https://github.com/dwradcliffe/intellicenter
[releases-shield]: https://img.shields.io/github/v/release/josehumbertoco/intellicenter
[releases]: https://github.com/josehumbertoco/intellicenter/releases
[license-shield]: https://img.shields.io/github/license/josehumbertoco/intellicenter
[tests-shield]: https://github.com/josehumbertoco/intellicenter/actions/workflows/tests.yaml/badge.svg
[tests]: https://github.com/josehumbertoco/intellicenter/actions/workflows/tests.yaml
