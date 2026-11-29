# ScamAlert Brand Guidelines

**Brand Name:** ScamAlert  
**Descriptor:** Community-Powered Digital Fraud Intelligence and Early Warning System  
**Tagline:** *One report. Shared intelligence. A safer digital community.*

---

## 1. Visual Identity & Emblem Construction

The ScamAlert mark merges a **protective outer shield** with an **inner hexagonal intelligence hub** linked to three peripheral sensor nodes. This visually communicates two foundational principles:
1. **Protection (Shield):** Proactive defense against digital fraud, phishing, and malicious payment links.
2. **Collective Intelligence (Connected Nodes):** When one citizen reports a suspicious message or indicator, correlated telemetry protects the wider community.

### Design Exploration (`brand/concepts/`)
- `concept_a_shield_network.svg` (**Selected**): Cyber shield enclosing a hexagonal hub and connected intelligence nodes.
- `concept_b_radar_shield.svg`: Radar pulse waves within a shield perimeter.
- `concept_c_beacon_nexus.svg`: Triangular warning beacon integrated into a mesh nexus.

---

## 2. Official Brand Asset Inventory (`brand/`)

| Asset | Purpose | Location |
|---|---|---|
| High-Res Raster Emblem | Master source emblem (1024x1024) | `brand/scamalert_icon_1024.png` |
| Transparent Symbol PNG | UI headers, overlays, splash screens | `brand/scamalert_symbol_transparent.png`, `brand/scamalert_symbol_512.png` |
| Navy App Icon Master | Store/desktop rounded dark icon (1024x1024) | `brand/scamalert_app_icon_navy_1024.png` |
| Pure Vector Symbol | Scalable shield + hub SVG | `brand/scamalert_symbol.svg` |
| Dark Theme Horizontal Lockup | Dark navbars, hero banners | `brand/scamalert_logo_dark.svg` |
| Light Theme Horizontal Lockup | White backgrounds, documentation headers | `brand/scamalert_logo_light.svg` |
| Monochrome Lockup | Printouts, low-color notification badges | `brand/scamalert_logo_mono.svg` |

**Web & PWA Assets (`web/public/`):** `favicon.svg`, `favicon.png`, `favicon.ico`, `icon-192.png`, `icon-512.png`, `shield.svg`, `logo-dark.svg`, `logo-light.svg`.  
**Android Launcher & Notification Assets (`mobile/android/app/src/main/res/`):** `mipmap-mdpi` through `mipmap-xxxhdpi` (`ic_launcher.png`), adaptive layers (`ic_launcher_foreground.xml`, `ic_launcher_monochrome.xml`, `mipmap-anydpi-v26/ic_launcher.xml`), splash (`launch_background.xml`), and monochrome status-bar notification icon (`ic_stat_scamalert.xml`).

---

## 3. Official Color Palette

| Role | Name | Hex Code | Usage |
|---|---|---|---|
| Primary Canvas | Midnight Navy | `#0B1220` | App backgrounds, dark navbar, icon canvas |
| Elevated Surface | Deep Slate | `#111827` | Cards, panels, modals in dark theme |
| Secondary Accent | Intelligence Teal | `#14B8A6` | Safe verdicts, verified status, network gradients |
| Primary Brand Accent | Electric Trust Blue | `#2563EB` | Interactive buttons, shield highlights, links |
| Light Theme Surface | Crisp Soft White | `#F8FAFC` | Light background surfaces |
| Severe Warning | Crimson Alert | `#EF4444` | `HIGH_RISK` verdicts and critical advisories |
| Caution / Suspicious | Amber Warn | `#F59E0B` | `SUSPICIOUS` verdicts and official disclaimers |

---

## 4. Typography & Usage Rules

- **Primary UI Font:** `Inter` / `Plus Jakarta Sans` (clean geometric sans-serif).
- **Technical & Telemetry Font:** `JetBrains Mono` (risk scores, IOC hashes, timestamps, evaluation badges).
- **Clear Space:** Maintain at least 20% of the emblem height around all lockups.
- **Misuse Avoidance:** Do not stretch non-uniformly, alter the shield-to-node geometry, or render the dark-text wordmark over `#0B1220` dark backgrounds.
