# AutoMAutist for Home Assistant

> **AutoMAutist REST** — *Representational State Transfer* for your smart home and **cognitive rest** for your body and mind.

Official Home Assistant Custom Integration (HACS) that connects **Home Assistant** to your **AutoMAutist REST Server** (running either as a Home Assistant Add-on or standalone on Docker/Linux).

## Features
* **Zero-Config Auto-Discovery:** Automatically discovered in **Settings → Devices & Services** via Home Assistant Supervisor Discovery (`hassio`) or LAN mDNS/Zeroconf (`_automautist._tcp.local.`).
* **Real-Time Cognitive & Sensory Sensors:** Exposes your active mental state, sensory profile, active communication card directives (`/assist/card/`) and open tasks directly as Home Assistant sensors.
* **Actionable Home Assistant Services:** Start tasks, snooze/supersnooze alerts, acknowledge tasks and log mood/cognitive states directly from Home Assistant automations, NFC tags or dashboards.

## Installation
1. Install and start the **AutoMAutist REST Server** Add-on (or run it standalone on port `19761`).
2. Add `https://github.com/gowildchild/AutoMAutist-homeassistant` as a Custom Repository in **HACS → Integrations** and install **AutoMAutist**.
3. Restart Home Assistant; **AutoMAutist REST Server** will appear automatically under **Settings → Devices & Services → Discovered**.

*(See `OLD-README.md` for the original roadmap and hardware vision.)*
