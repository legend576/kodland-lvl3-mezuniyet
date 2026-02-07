
import discord
from discord.ext import commands
import sqlite3
import json
import random

TOKEN = "MTQwNDE1MjUxNzg1NTgwNTUyMQ.GsHOwL.MhLq7CEXE4FeL5DisvkpfP04UktuV94UY7kjU0"

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)

conn = sqlite3.connect("kariyer.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    teknoloji INTEGER DEFAULT 0,
    sanat INTEGER DEFAULT 0,
    spor INTEGER DEFAULT 0,
    liderlik INTEGER DEFAULT 0,
    analiz INTEGER DEFAULT 0,
    yaraticilik INTEGER DEFAULT 0
)
""")
conn.commit()

def ensure_user(user_id):
    cursor.execute("SELECT * FROM users WHERE user_id=?", (user_id,))
    if cursor.fetchone() is None:
        cursor.execute("INSERT INTO users (user_id) VALUES (?)", (user_id,))
        conn.commit()

def add_point(user_id, column):
    cursor.execute(f"UPDATE users SET {column} = {column} + 1 WHERE user_id=?", (user_id,))
    conn.commit()

def get_data(user_id):
    cursor.execute("SELECT * FROM users WHERE user_id=?", (user_id,))
    return cursor.fetchone()

with open("meslekler.json", "r", encoding="utf-8") as f:
    meslekler = json.load(f)

def sektore_gore_meslek(sektor):
    uygun = [m for m in meslekler if m["sektor"] == sektor]
    return random.choice(uygun) if uygun else None

class TestView(discord.ui.View):
    def __init__(self, user_id):
        super().__init__(timeout=60)
        self.user_id = user_id

    @discord.ui.button(label="Kod yazmayı severim", style=discord.ButtonStyle.primary)
    async def tech(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.user_id: return
        add_point(self.user_id, "teknoloji")
        add_point(self.user_id, "analiz")
        await interaction.response.send_message("Cevap kaydedildi.", ephemeral=True)

    @discord.ui.button(label="Yaratıcı işler yaparım", style=discord.ButtonStyle.success)
    async def art(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.user_id: return
        add_point(self.user_id, "sanat")
        add_point(self.user_id, "yaraticilik")
        await interaction.response.send_message("Cevap kaydedildi.", ephemeral=True)

    @discord.ui.button(label="Rekabeti severim", style=discord.ButtonStyle.danger)
    async def sport(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.user_id: return
        add_point(self.user_id, "spor")
        await interaction.response.send_message("Cevap kaydedildi.", ephemeral=True)

    @discord.ui.button(label="İnsan yönetebilirim", style=discord.ButtonStyle.secondary)
    async def leader(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.user_id: return
        add_point(self.user_id, "liderlik")
        await interaction.response.send_message("Cevap kaydedildi.", ephemeral=True)

@bot.tree.command(name="kariyer_test")
async def kariyer_test(interaction: discord.Interaction):
    ensure_user(interaction.user.id)
    view = TestView(interaction.user.id)
    await interaction.response.send_message(
        "Mini game başladı. Sana uygun alanı belirliyoruz.",
        view=view
    )

@bot.tree.command(name="sonuc")
async def sonuc(interaction: discord.Interaction):
    data = get_data(interaction.user.id)
    if not data:
        await interaction.response.send_message("Önce /kariyer_test yap.")
        return

    _, teknoloji, sanat, spor, liderlik, analiz, yaraticilik = data

    skorlar = {
        "Teknoloji": teknoloji + analiz,
        "Sanat": sanat + yaraticilik,
        "Spor": spor,
        "Yönetim": liderlik
    }

    en_sektor = max(skorlar, key=skorlar.get)
    meslek = sektore_gore_meslek(en_sektor)

    if teknoloji > spor:
        oyun = "Strateji ve Zeka Oyunları"
    elif spor > teknoloji:
        oyun = "Rekabetçi FPS / Spor Oyunları"
    elif yaraticilik > analiz:
        oyun = "Sandbox Oyunları"
    else:
        oyun = "RPG ve Hikaye Oyunları"

    mesaj = f"""
Kariyer Sonucun:

Ana sektör: {en_sektor}
Önerilen meslek: {meslek['meslek']}

Yatkın olduğun oyun türü:
{oyun}
"""

    await interaction.response.send_message(mesaj)

@bot.event
async def on_ready():
    await bot.tree.sync()
    print("Bot aktif.")

bot.run(TOKEN)
