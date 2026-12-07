# AutoMAutist for Home Assistant

> **AutoMAutist REST** — *Representational State Transfer* for your smart home and **cognitive rest** for your body & mind.

Official Home Assistant Custom Integration (HACS) that connects **Home Assistant** to your **AutoMAutist REST Server** (running either as a Home Assistant Add-on or standalone on Docker/Linux).

## Prerequisites: AutoMAutist REST Server

This integration connects Home Assistant to the **[AutoMAutist REST Server](https://github.com/gowildchild/AutoMAutist)** (available both as a **Home Assistant Add-on** and as a **Standalone Docker/Linux Server**).

[![Open your Home Assistant instance and show the add add-on repository dialog with a specific repository URL pre-filled.](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2Fgowildchild%2FAutoMAutist)


1. Install and start the **AutoMAutist REST Server** from [`gowildchild/AutoMAutist`](https://github.com/gowildchild/AutoMAutist) (or run it standalone on port `19761`).
2. Add `https://github.com/gowildchild/AutoMAutist-homeassistant` as a Custom Repository in **HACS → Integrations** and install **AutoMAutist**.
3. Restart Home Assistant; **AutoMAutist REST Server** will appear automatically under **Settings → Devices & Services → Discovered**.


## Features
* **Zero-Config Auto-Discovery:** Automatically discovered in **Settings → Devices & Services** via Home Assistant Supervisor Discovery (`hassio`) or LAN mDNS/Zeroconf (`_automautist._tcp.local.`).
* **Real-Time Cognitive & Sensory Sensors:** Exposes your active mental state, sensory profile, active communication card directives (`/assist/card/`) and open tasks directly as Home Assistant sensors.
* **Actionable Home Assistant Services:** Start tasks, snooze/supersnooze alerts, acknowledge tasks and log mood/cognitive states directly from Home Assistant automations, NFC tags or dashboards.

## Installation
1. Install and start the **AutoMAutist REST Server** Add-on (or run it standalone on port `19761`).
2. Add `https://github.com/gowildchild/AutoMAutist-homeassistant` as a Custom Repository in **HACS → Integrations** and install **AutoMAutist**.
3. Restart Home Assistant; **AutoMAutist REST Server** will appear automatically under **Settings → Devices & Services → Discovered**.

*(See `OLD-README.md` for the original roadmap and hardware vision.)*
