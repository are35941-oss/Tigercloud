#!/bin/bash
echo "⚡ Installing TigerCloud Docker VPS Manager..."

# 1. Install Docker & Python dependencies
apt-get update && apt-get install -y docker.io python3 python3-pip
systemctl enable --now docker
pip3 install -U discord.py

# 2. Build the TigerCloud Ubuntu 22.04 base image
echo "🐳 Building tigercloud-ubuntu:22.04 image..."
docker build -t tigercloud-ubuntu:22.04 .

# 3. Ask for Bot Token and Owner ID
echo ""
read -p "🔑 Enter your Discord Bot Token: " BOT_TOKEN
read -p "👑 Enter your Discord Owner ID: " OWNER_ID

# 4. Automatically update bot.py
if [ -f "bot.py" ]; then
    sed -i "s|TOKEN = \"YOUR_DISCORD_BOT_TOKEN\"|TOKEN = \"$BOT_TOKEN\"|g" bot.py
    sed -i "s|ADMIN_IDS = \[123456789012345678\]|ADMIN_IDS = [$OWNER_ID]|g" bot.py
    echo "✅ Token and Owner ID automatically saved in bot.py!"
else
    echo "❌ Error: bot.py not found in this folder!"
    exit 1
fi

echo ""
echo "🚀 Setup Complete! Ab bot start karne ke liye run karein:"
echo "python3 bot.py"
