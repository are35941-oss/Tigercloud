# ⚡ TigerCloud VPS Manager Bot (Docker Edition)

A high-performance, Discord-based Docker VPS management bot designed with the signature **TigerCloud** electric cyan and gold theme. Deploy, manage, and access full Ubuntu 22.04 cloud instances directly from Discord with one-click `tmate` SSH tunneling and interactive control panels.

---

## ✨ Features

* **🐳 Docker Container Orchestration:** Fast, lightweight Ubuntu 22.04 VPS deployment with custom CPU and RAM allocation.
* **🖥️ Interactive Control Panel (`/manage`):** Manage your server with sleek Discord UI buttons (**Start**, **Stop**, **Restart**, **Reinstall OS**, and **SSH / Terminal**).
* **🔐 Instant Browser & Terminal SSH:** Generates secure, on-demand `tmate` SSH and Web Terminal links directly inside your container.
* **🎨 Custom Branding:** Automatically embeds your TigerCloud logo as the thumbnail, author icon, and footer icon.
* **⚡ Automated Setup:** Interactive `setup.sh` script that installs dependencies, builds the custom Ubuntu image, and automatically configures your Bot Token and Owner ID.

---

## 📁 Project Structure

```text
tigercloud-vps/
├── bot.py          # Main Discord bot & Docker control logic
├── Dockerfile      # Custom Ubuntu 22.04 image with SSH & tmate pre-installed
├── setup.sh        # Automated installer & configuration script
├── database.json   # Local JSON database for tracking user VPS instances
├── logo.png        # TigerCloud branding icon & thumbnail
└── README.md       # Documentation & setup guide
```

---

## 🚀 Step-by-Step Setup Guide

### Prerequisites
* A Linux VPS or Dedicated Server (**Ubuntu 20.04 / 22.04** or **Debian 11 / 12** recommended) with `root` access.
* A Discord Bot Token from the [Discord Developer Portal](https://discord.com/developers/applications).
* Your Discord User ID (Enable **Developer Mode** in Discord Settings → Advanced → Right-click your profile → **Copy User ID**).

---

### Step 1: Upload & Extract Files
Upload `tigercloud-vps-manager.zip` to your server (via SFTP, Termius, or `scp`) and extract it:

```bash
apt-get update && apt-get install -y unzip
unzip tigercloud-vps-manager.zip
cd tigercloud-vps
```

*(Make sure your `logo.png` file is inside the `tigercloud-vps` folder so the embed thumbnails display properly.)*

---

### Step 2: Run the Automated Installer (`setup.sh`)
Give execution permissions to `setup.sh` and run it:

```bash
chmod +x setup.sh
./setup.sh
```

During the installation:
1. It will automatically install **Docker**, **Python 3**, and **`discord.py`**.
2. It will build the custom **`tigercloud-ubuntu:22.04`** base image from the `Dockerfile`.
3. It will prompt you in the terminal to enter your **Bot Token** and **Owner ID**:
   ```text
   🔑 Enter your Discord Bot Token: YOUR_TOKEN_HERE
   👑 Enter your Discord Owner ID: YOUR_USER_ID_HERE
   ```
   The script will automatically save both values inside `bot.py`.

---

### Step 3: Start the Bot
Once the setup finishes, launch the bot:

```bash
python3 bot.py
```

#### 💡 Run 24/7 in the Background (Recommended)
To keep the bot running even after you close your SSH terminal, use `screen` or `tmux`:

```bash
apt-get install -y screen
screen -S tigercloud
python3 bot.py
```
Press `Ctrl + A`, then `D` to detach from the screen session safely. To view the bot console again later, run `screen -r tigercloud`.

---

## 🎮 Bot Commands

### 👑 Admin Commands (Owner Only)
| Command | Arguments | Description |
| :--- | :--- | :--- |
| `/create-vps` | `user`, `ram` (GB), `cpu` (Cores) | Deploys a new Docker Ubuntu VPS for a user and generates a root password. |
| `/delete-vps` | `user` | Permanently stops and deletes a user's VPS container and database record. |
| `/list-vps` | *None* | Lists all active TigerCloud VPS instances, owners, specs, and online status. |

### 👤 User Commands
| Command | Description |
| :--- | :--- |
| `/manage` | Opens your interactive VPS Control Panel with **Start**, **Stop**, **Restart**, **SSH / Terminal**, and **Reinstall OS** buttons. |

---

## 🛠️ Troubleshooting

* **Slash commands not showing up in Discord?**
  Wait 1–2 minutes after starting `bot.py` for Discord to sync global commands, or kick and re-invite the bot ensuring the **`applications.commands`** scope is checked in the OAuth2 URL Generator.
* **Docker permission errors?**
  Make sure you are running `setup.sh` and `bot.py` as `root` (or a user added to the `docker` group).
* **Logo not appearing in embeds?**
  Verify that `logo.png` is present in the exact same directory where you run `python3 bot.py`.
