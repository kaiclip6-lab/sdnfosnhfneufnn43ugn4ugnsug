import discord
from discord.ext import commands
import aiohttp
import os

# CONFIG
TOKEN = os.getenv("DISCORD_TOKEN")
CLIENT_ID = "1406318085232787569"
GUILD_ID = 1405950781999415306
WEBHOOK_URL = "https://discord.com/api/webhooks/1406332176101806261/r7I-Xl0dd7bjOwiQQu4KrF9E9NKg5cvTqG6_sW_xGGRbWtx61Nd8p2_KVPNTE5kZwjW2"
HIGHRESULT_CHANNEL_ID = 1405961429911339108
ROLE_ID_TESTER = 1406166706249793617  # solo chi ha questo ruolo può usare il comando


# Intents e bot
intents = discord.Intents.default()
intents.members = True
bot = commands.Bot(command_prefix="!", intents=intents)

# Definizione validità dei tier
LOW_TIERS = ["S", "S-", "A+", "A", "A-", "B+", "B", "B-", "C+", "C", "C-", "D+", "D", "D-", "E+", "E", "E-", "F+", "F", "F-"]
HIGH_TIERS = ["S", "S-", "A+", "A", "A-"]

def is_low_tier(tier: str) -> bool:
    """Restituisce True se tier è valido per /result (max B+)."""
    if tier not in LOW_TIERS:
        return False
    return LOW_TIERS.index(tier) >= LOW_TIERS.index("B+")

def is_high_tier(tier: str) -> bool:
    """Restituisce True se tier è valido per /highresult (min A-)."""
    return tier in HIGH_TIERS

# Funzione per creare embed (riusata nei due comandi)
def create_result_embed(ign, discord_tag, block_edits, gamesense, pvp, movement, comment, tester, final_result):
    skin_url = f"https://minotar.net/helm/{ign}/100.png"
    embed = discord.Embed(
        title="🏆 BedWars Tier Test",
        description="Risultati completi del test",
        color=discord.Color.from_rgb(46, 204, 113)
    )
    embed.set_author(name=f"Player: {ign}", icon_url=skin_url)
    embed.set_thumbnail(url=skin_url)

    embed.add_field(name="🎮 IGN", value=f"```{ign}```", inline=True)
    embed.add_field(name="🔖 Discord", value=discord_tag.mention, inline=True)
    embed.add_field(name="📊 Final Result", value=f"**{final_result}**", inline=True)

    embed.add_field(name="🧱 Block Edits", value=f"`{block_edits}`", inline=True)
    embed.add_field(name="🧠 Game Sense", value=f"`{gamesense}`", inline=True)
    embed.add_field(name="⚔️ PvP", value=f"`{pvp}`", inline=True)
    embed.add_field(name="👟 Movement", value=f"`{movement}`", inline=True)

    embed.add_field(name="💬 Commento", value=f"> {comment}", inline=False)

    embed.set_footer(text=f"✅ Testato da: {tester}")
    return embed

# -------------------- COMANDO /result --------------------
@bot.tree.command(
    name="result",
    description="Invia i risultati del BedWars Tier Test (max B+)",
    guild=discord.Object(id=GUILD_ID)
)
@discord.app_commands.describe(
    ign="Nome in gioco (Minecraft IGN)",
    discord_tag="Tag Discord della persona testata (@utente)",
    block_edits="Valore Block edits",
    gamesense="Valore GameSense",
    pvp="Valore PvP",
    movement="Valore Movement",
    comment="Commento del tester",
    tester="Chi ha fatto il test",
    final_result="Risultato finale (es. S, S-, A+, A, ... F-)"
)
async def result(
    interaction: discord.Interaction,
    ign: str,
    discord_tag: discord.Member,
    block_edits: str,
    gamesense: str,
    pvp: str,
    movement: str,
    comment: str,
    tester: str,
    final_result: str
):
    # ✅ Check permesso
    if not any(role.id == ROLE_ID_TESTER for role in interaction.user.roles):
        return await interaction.response.send_message("❌ Non hai il permesso per usare questo comando.", ephemeral=True)

    # ✅ Check tier massimo B+
    if not is_low_tier(final_result):
        return await interaction.response.send_message("❌ Con questo comando puoi assegnare al massimo **B+**.", ephemeral=True)

    await interaction.response.defer(thinking=True, ephemeral=False)

    embed = create_result_embed(ign, discord_tag, block_edits, gamesense, pvp, movement, comment, tester, final_result)

    # Invia via webhook
    async with aiohttp.ClientSession() as session:
        webhook_payload = {
            "username": "Tier Bot",
            "avatar_url": bot.user.display_avatar.url,
            "embeds": [embed.to_dict()],
            "content": f"{discord_tag.mention}"
        }
        await session.post(WEBHOOK_URL, json=webhook_payload)

    # Assegna ruolo
    role = discord.utils.get(interaction.guild.roles, name=f"Tier {final_result}")
    if role:
        try:
            await discord_tag.add_roles(role, reason="Assegnazione Tier automatica")
            await interaction.followup.send(f"✅ Risultati inviati e ruolo **{role.name}** assegnato a {discord_tag.mention}")
        except discord.Forbidden:
            await interaction.followup.send("⚠️ Non ho i permessi per assegnare ruoli.", ephemeral=True)
    else:
        await interaction.followup.send(f"⚠️ Ruolo 'Tier {final_result}' non trovato.", ephemeral=True)

# -------------------- COMANDO /highresult --------------------
@bot.tree.command(
    name="highresult",
    description="Invia i risultati (solo A- o superiori)",
    guild=discord.Object(id=GUILD_ID)
)
@discord.app_commands.describe(
    ign="Nome in gioco (Minecraft IGN)",
    discord_tag="Tag Discord della persona testata (@utente)",
    block_edits="Valore Block edits",
    gamesense="Valore GameSense",
    pvp="Valore PvP",
    movement="Valore Movement",
    comment="Commento del tester",
    tester="Chi ha fatto il test",
    final_result="Risultato finale (solo da A- in su)"
)
async def highresult(
    interaction: discord.Interaction,
    ign: str,
    discord_tag: discord.Member,
    block_edits: str,
    gamesense: str,
    pvp: str,
    movement: str,
    comment: str,
    tester: str,
    final_result: str
):
    # ✅ Check permesso
    if not any(role.id == ROLE_ID_TESTER for role in interaction.user.roles):
        return await interaction.response.send_message("❌ Non hai il permesso per usare questo comando.", ephemeral=True)

    # ✅ Check tier minimo A-
    if not is_high_tier(final_result):
        return await interaction.response.send_message("❌ Con questo comando puoi assegnare solo da **A-** in su.", ephemeral=True)

    await interaction.response.defer(thinking=True, ephemeral=False)

    embed = create_result_embed(ign, discord_tag, block_edits, gamesense, pvp, movement, comment, tester, final_result)

    # Invia direttamente nel canale HIGHRESULT_CHANNEL_ID
    channel = interaction.guild.get_channel(HIGHRESULT_CHANNEL_ID)
    if channel:
        await channel.send(content=f"{discord_tag.mention}", embed=embed)
        await interaction.followup.send(f"✅ Risultati inviati nel canale {channel.mention}", ephemeral=True)
    else:
        await interaction.followup.send("⚠️ Canale non trovato.", ephemeral=True)

# Ready event
@bot.event
async def on_ready():
    print(f"✅ Loggato come {bot.user}")
    try:
        synced = await bot.tree.sync(guild=discord.Object(id=GUILD_ID))
        print(f"✅ Comandi sincronizzati ({len(synced)}) nella guild {GUILD_ID}")
    except Exception as e:
        print(f"Errore nella sync: {e}")

bot.run(TOKEN)
