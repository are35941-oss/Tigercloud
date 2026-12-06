import discord
from discord import app_commands
from discord.ui import View, Button
import subprocess
import json
import os
import asyncio
import random
import string

# ================= CONFIGURATION =================
TOKEN = "YOUR_DISCORD_BOT_TOKEN"
ADMIN_IDS = [123456789012345678]  # Replace with your Discord User ID
DOCKER_IMAGE = "tigercloud-ubuntu:22.04"
LOGO_PATH = "logo.png"

# Theme Colors (Electric Cyan & Gold)
COLOR_CYAN = 0x00F0FF
COLOR_GOLD = 0xFFD700
COLOR_ERROR = 0xFF3355

DB_FILE = "database.json"

# ================= DATABASE HELPERS =================
def load_db():
    if not os.path.exists(DB_FILE):
        with open(DB_FILE, "w") as f:
            json.dump({"vps": {}}, f)
    with open(DB_FILE, "r") as f:
        return json.load(f)

def save_db(data):
    with open(DB_FILE, "w") as f:
        json.dump(data, f, indent=4)

def run_cmd(cmd):
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return result.returncode, result.stdout.strip(), result.stderr.strip()

def generate_password(length=12):
    chars = string.ascii_letters + string.digits
    return ''.join(random.choice(chars) for _ in range(length))

# ================= EMBED BUILDER =================
def create_tiger_embed(title, description, color=COLOR_CYAN):
    embed = discord.Embed(title=title, description=description, color=color)
    embed.set_author(name="TigerCloud VPS Manager", icon_url="attachment://logo.png")
    embed.set_thumbnail(url="attachment://logo.png")
    embed.set_footer(text="Powered by TigerCloud Docker Engine • High-Performance Cloud", icon_url="attachment://logo.png")
    return embed

def get_logo_file():
    if os.path.exists(LOGO_PATH):
        return discord.File(LOGO_PATH, filename="logo.png")
    return None

# ================= INTERACTIVE PANEL VIEW =================
class VPSControlView(View):
    def __init__(self, owner_id: str, container_name: str):
        super().__init__(timeout=None)
        self.owner_id = owner_id
        self.container_name = container_name

    async def check_owner(self, interaction: discord.Interaction):
        if str(interaction.user.id) != self.owner_id and interaction.user.id not in ADMIN_IDS:
            await interaction.response.send_message("❌ You do not own this VPS.", ephemeral=True)
            return False
        return True

    @discord.ui.button(label="Start", style=discord.ButtonStyle.success, emoji="▶️")
    async def start_btn(self, interaction: discord.Interaction, button: Button):
        if not await self.check_owner(interaction): return
        await interaction.response.defer(ephemeral=True)
        code, out, err = run_cmd(f"docker start {self.container_name}")
        msg = f"✅ **{self.container_name}** is now **ONLINE**." if code == 0 else f"❌ Error: `{err}`"
        await interaction.followup.send(msg, ephemeral=True)

    @discord.ui.button(label="Stop", style=discord.ButtonStyle.danger, emoji="⏹️")
    async def stop_btn(self, interaction: discord.Interaction, button: Button):
        if not await self.check_owner(interaction): return
        await interaction.response.defer(ephemeral=True)
        code, out, err = run_cmd(f"docker stop {self.container_name}")
        msg = f"🛑 **{self.container_name}** has been **STOPPED**." if code == 0 else f"❌ Error: `{err}`"
        await interaction.followup.send(msg, ephemeral=True)

    @discord.ui.button(label="Restart", style=discord.ButtonStyle.primary, emoji="🔄")
    async def restart_btn(self, interaction: discord.Interaction, button: Button):
        if not await self.check_owner(interaction): return
        await interaction.response.defer(ephemeral=True)
        code, out, err = run_cmd(f"docker restart {self.container_name}")
        msg = f"🔄 **{self.container_name}** restarted successfully." if code == 0 else f"❌ Error: `{err}`"
        await interaction.followup.send(msg, ephemeral=True)

    @discord.ui.button(label="SSH / Terminal", style=discord.ButtonStyle.secondary, emoji="💻")
    async def ssh_btn(self, interaction: discord.Interaction, button: Button):
        if not await self.check_owner(interaction): return
        await interaction.response.defer(ephemeral=True)

        # Check if container is running
        _, state, _ = run_cmd(f"docker inspect -f '{{{{.State.Running}}}}' {self.container_name}")
        if state != "true":
            await interaction.followup.send("⚠️ Start your VPS first before generating an SSH session.", ephemeral=True)
            return

        # 1. Start sshx in background & extract URL
        sshx_cmd = (
            f"docker exec {self.container_name} bash -c "
            "\"pkill -f sshx || true; "
            "nohup sshx > /tmp/sshx.log 2>&1 & "
            "sleep 3; "
            "grep -oE 'https://sshx.io/s/[a-zA-Z0-9#_-]+' /tmp/sshx.log | head -n 1\""
        )
        _, sshx_url, _ = run_cmd(sshx_cmd)

        # 2. Start Pinggy TCP tunnel for port 22 & extract SSH command
        pinggy_cmd = (
            f"docker exec {self.container_name} bash -c "
            "\"service ssh start >/dev/null 2>&1; "
            "pkill -f pinggy.io || true; "
            "nohup ssh -p 443 -o StrictHostKeyChecking=no -o ServerAliveInterval=30 -R0:localhost:22 tcp@a.pinggy.io > /tmp/pinggy.log 2>&1 & "
            "sleep 4; "
            "grep -oE 'tcp://[a-zA-Z0-9.-]+:[0-9]+' /tmp/pinggy.log | head -n 1\""
        )
        _, pinggy_tcp, _ = run_cmd(pinggy_cmd)

        # Format Pinggy tcp://host:port into ssh command
        pinggy_ssh = "Failed to generate Pinggy tunnel"
        if pinggy_tcp and "tcp://" in pinggy_tcp:
            host_port = pinggy_tcp.replace("tcp://", "")
            host, port = host_port.split(":")
            pinggy_ssh = f"ssh -p {port} root@{host}"

        sshx_display = sshx_url if sshx_url else "Failed to generate sshx link"

        db = load_db()
        root_pass = db["vps"].get(self.owner_id, {}).get("password", "tigercloud")

        embed = create_tiger_embed(
            "🔐 TigerCloud Instant SSH & Web Terminal",
            f"Your connection details for `{self.container_name}` are ready:\n\n"
            f"🌐 **Web Terminal (`sshx`):**\n{sshx_display}\n\n"
            f"💻 **Termius / Terminal (`Pinggy`):**\n```bash\n{pinggy_ssh}\n```\n"
            f"🔑 **Root Password:** ||`{root_pass}`||\n\n"
            f"*Note: Free Pinggy tunnels stay active for ~60 mins per session.*",
            COLOR_GOLD
        )
        file = get_logo_file()
        await interaction.followup.send(embed=embed, file=file, ephemeral=True)

    @discord.ui.button(label="Reinstall OS", style=discord.ButtonStyle.danger, emoji="⚠️")
    async def reinstall_btn(self, interaction: discord.Interaction, button: Button):
        if not await self.check_owner(interaction): return
        await interaction.response.defer(ephemeral=True)

        db = load_db()
        vps_data = db["vps"].get(self.owner_id)
        if not vps_data:
            await interaction.followup.send("❌ VPS record not found.", ephemeral=True)
            return

        ram = vps_data["ram"]
        cpu = vps_data["cpu"]
        new_pass = generate_password()

        run_cmd(f"docker rm -f {self.container_name}")
        create_cmd = (
            f"docker run -d --name {self.container_name} --hostname tigercloud-vps "
            f"--memory={ram}g --cpus={cpu} --privileged --restart=unless-stopped {DOCKER_IMAGE}"
        )
        code, _, err = run_cmd(create_cmd)
        if code == 0:
            run_cmd(f"docker exec {self.container_name} bash -c \"echo 'root:{new_pass}' | chpasswd\"")
            vps_data["password"] = new_pass
            save_db(db)
            await interaction.followup.send(f"♻️ **OS Reinstalled!** New root password: `{new_pass}`", ephemeral=True)
        else:
            await interaction.followup.send(f"❌ Reinstall failed: `{err}`", ephemeral=True)

# ================= BOT CLIENT =================
class TigerCloudBot(discord.Client):
    def __init__(self):
        intents = discord.Intents.default()
        super().__init__(intents=intents)
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        await self.tree.sync()

bot = TigerCloudBot()

@bot.event
async def on_ready():
    print(f"⚡ TigerCloud VPS Manager logged in as {bot.user}")
    await bot.change_presence(activity=discord.Game(name="TigerCloud VPS | /manage"))

# ================= SLASH COMMANDS =================
@bot.tree.command(name="create-vps", description="[Admin] Deploy a new Docker VPS for a user")
@app_commands.describe(user="Target Discord user", ram="RAM in GB (e.g. 2, 4, 8)", cpu="CPU Cores (e.g. 1, 2, 4)")
async def create_vps(interaction: discord.Interaction, user: discord.Member, ram: int = 2, cpu: float = 1.0):
    if interaction.user.id not in ADMIN_IDS:
        await interaction.response.send_message("❌ Admin permission required.", ephemeral=True)
        return

    await interaction.response.defer()
    db = load_db()
    uid = str(user.id)

    if uid in db["vps"]:
        await interaction.followup.send(f"⚠️ {user.mention} already owns a VPS (`{db['vps'][uid]['name']}`).")
        return

    container_name = f"tc-vps-{uid[-6:]}"
    root_pass = generate_password()

    cmd = (
        f"docker run -d --name {container_name} --hostname tigercloud-vps "
        f"--memory={ram}g --cpus={cpu} --privileged --restart=unless-stopped {DOCKER_IMAGE}"
    )
    code, _, err = run_cmd(cmd)

    if code != 0:
        await interaction.followup.send(f"❌ Docker deployment failed:\n```{err}```")
        return

    run_cmd(f"docker exec {container_name} bash -c \"echo 'root:{root_pass}' | chpasswd\"")

    db["vps"][uid] = {
        "name": container_name,
        "ram": ram,
        "cpu": cpu,
        "os": "Ubuntu 22.04 LTS",
        "password": root_pass
    }
    save_db(db)

    embed = create_tiger_embed(
        "⚡ New TigerCloud VPS Deployed!",
        f"**Owner:** {user.mention}\n"
        f"**Instance ID:** `{container_name}`\n"
        f"**Specs:** `{cpu} vCPU` | `{ram} GB RAM` | `Ubuntu 22.04`\n"
        f"**Root Password:** ||`{root_pass}`||\n\n"
        f"Use `/manage` anytime to control your server and open an SSH terminal.",
        COLOR_GOLD
    )
    file = get_logo_file()
    await interaction.followup.send(embed=embed, file=file)

@bot.tree.command(name="manage", description="Open your TigerCloud VPS Control Panel")
async def manage(interaction: discord.Interaction):
    db = load_db()
    uid = str(interaction.user.id)

    if uid not in db["vps"]:
        await interaction.response.send_message("❌ You don't have an active VPS. Ask an admin to deploy one!", ephemeral=True)
        return

    vps = db["vps"][uid]
    cname = vps["name"]

    _, status, _ = run_cmd(f"docker inspect -f '{{{{.State.Status}}}}' {cname}")
    status_badge = "🟢 ONLINE" if status == "running" else "🔴 OFFLINE"

    embed = create_tiger_embed(
        f"🖥️ Control Panel — {cname}",
        f"**Status:** {status_badge}\n"
        f"**Operating System:** `{vps['os']}`\n"
        f"**Allocated Resources:** `{vps['cpu']} vCPU` • `{vps['ram']} GB RAM`\n"
        f"**Root Password:** ||`{vps['password']}`||\n\n"
        f"Select an action below to manage your instance:",
        COLOR_CYAN
    )
    file = get_logo_file()
    view = VPSControlView(owner_id=uid, container_name=cname)
    await interaction.response.send_message(embed=embed, file=file, view=view)

@bot.tree.command(name="delete-vps", description="[Admin] Terminate and remove a user's VPS")
@app_commands.describe(user="User whose VPS will be deleted")
async def delete_vps(interaction: discord.Interaction, user: discord.Member):
    if interaction.user.id not in ADMIN_IDS:
        await interaction.response.send_message("❌ Admin permission required.", ephemeral=True)
        return

    await interaction.response.defer()
    db = load_db()
    uid = str(user.id)

    if uid not in db["vps"]:
        await interaction.followup.send("⚠️ This user does not have a VPS.")
        return

    cname = db["vps"][uid]["name"]
    run_cmd(f"docker rm -f {cname}")
    del db["vps"][uid]
    save_db(db)

    embed = create_tiger_embed(
        "🗑️ VPS Terminated",
        f"Instance `{cname}` belonging to {user.mention} has been permanently deleted.",
        COLOR_ERROR
    )
    file = get_logo_file()
    await interaction.followup.send(embed=embed, file=file)

@bot.tree.command(name="list-vps", description="[Admin] View all active TigerCloud VPS instances")
async def list_vps(interaction: discord.Interaction):
    if interaction.user.id not in ADMIN_IDS:
        await interaction.response.send_message("❌ Admin permission required.", ephemeral=True)
        return

    db = load_db()
    if not db["vps"]:
        await interaction.response.send_message("📭 No active VPS instances found.", ephemeral=True)
        return

    lines = []
    for uid, data in db["vps"].items():
        _, status, _ = run_cmd(f"docker inspect -f '{{{{.State.Status}}}}' {data['name']}")
        icon = "🟢" if status == "running" else "🔴"
        lines.append(f"{icon} **{data['name']}** — <@{uid}> (`{data['cpu']}C / {data['ram']}GB`)")

    embed = create_tiger_embed("🌐 Active TigerCloud Nodes", "\n".join(lines), COLOR_CYAN)
    file = get_logo_file()
    await interaction.response.send_message(embed=embed, file=file)

bot.run(TOKEN)
