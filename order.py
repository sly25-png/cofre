import os
TOKEN = os.getenv("TOKEN")
import discord
from discord.ext import commands
from discord import app_commands
from discord.ui import Modal, TextInput, View, Button
import logging
from datetime import datetime
from flask import Flask
import threading

# ----- LOGS -----
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("discord_bot")

# ----- KEEP ALIVE -----
app = Flask('')

@app.route('/')
def home():
    return "Bot is alive!"

def run_flask():
    # Render.com utilise la variable d'environnement PORT
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)

def keep_alive():
    t = threading.Thread(target=run_flask)
    t.daemon = True
    t.start()

# ----- CONFIG -----
TOKEN = os.getenv("DISCORD_TOKEN")

# IDs des salons
FORM_CHANNEL_ID = 1461839024367997011      
STAFF_CHANNEL_ID = 1461813969508499712     

# IDs des rôles
ROLE_ROOKIE_ID = 1419421022469361675       
ROLE_VERIF_ID = 1461815312616919277        

# ----- BOT CLASS -----
class MyBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.members = True             
        intents.message_content = True      
        super().__init__(command_prefix="!", intents=intents, help_command=None)

    async def setup_hook(self):
        self.add_view(FormView())
        self.add_view(StaffActionView())
        logger.info("Vues persistantes chargées.")

        try:
            synced = await self.tree.sync()
            logger.info(f"Synchronisation réussie : {len(synced)} commandes slash.")
        except Exception as e:
            logger.error(f"Erreur lors de la synchronisation : {e}")

    async def on_ready(self):
        if not self.user:
            return
        logger.info(f"Bot connecté : {self.user} (ID: {self.user.id})")

        try:
            channel = self.get_channel(FORM_CHANNEL_ID) or await self.fetch_channel(FORM_CHANNEL_ID)
            if not isinstance(channel, (discord.TextChannel, discord.Thread)):
                return

            already_sent = False
            async for message in channel.history(limit=20):
                if message.author == self.user and message.embeds:
                    if message.embeds[0].title == "⚠️ ATTENTION - LIRE AVANT DE POSTULER ⚠️":
                        already_sent = True
                        break

            if not already_sent:
                embed = discord.Embed(
                    title="⚠️ ATTENTION - LIRE AVANT DE POSTULER ⚠️",
                    description=(
                        "**1. L'ÂGE MINIMUM EST DE 15 ANS.**\n"
                        "**2. NE REJOIGNEZ PAS LA FAMILLE POUR UNE HISTOIRE D'AMOUR.**\n"
                        "**3. TOUT MENSONGE SUR L'ÂGE SERA SANCTIONNÉ.**\n\n"
                        "Si vous acceptez ces conditions, cliquez sur le bouton ci-dessous pour remplir le formulaire."
                    ),
                    color=discord.Color.red()
                )
                await channel.send(embed=embed, view=FormView())
        except Exception as e:
            logger.error(f"Erreur on_ready : {e}")

bot = MyBot()

# ----- SLASH COMMANDES BLOODS -----

@bot.tree.command(name="regles", description="Affiche les règles fondamentales du gang Bloods")
async def slash_regles(interaction: discord.Interaction):
    embed = discord.Embed(
        title="🩸 RÈGLES DES BLOODS",
        description=(
            "1. **Loyauté absolue** : La famille passe avant tout.\n"
            "2. **Respect** : Respecte tes supérieurs et tes frères de sang.\n"
            "3. **Discrétion** : Ce qui se passe dans le gang reste dans le gang.\n"
            "4. **Solidarité** : On ne laisse jamais un frère derrière.\n"
            "5. **Discipline** : Les ordres ne sont pas des suggestions."
        ),
        color=discord.Color.red()
    )
    embed.set_footer(text="Blood In, Blood Out.")
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="infos", description="Informations générales sur le gang")
async def slash_infos(interaction: discord.Interaction):
    embed = discord.Embed(
        title="🔴 INFORMATIONS BLOODS",
        description="Le gang des Bloods est une organisation soudée basée sur l'honneur et le respect du sang.",
        color=discord.Color.red()
    )
    embed.add_field(name="Couleur", value="Rouge (Red set)", inline=True)
    embed.add_field(name="Signe", value="B-Walk", inline=True)
    embed.add_field(name="Localisation", value="Quartier Sud", inline=False)
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="grade", description="Affiche la hiérarchie du gang")
async def slash_grade(interaction: discord.Interaction):
    embed = discord.Embed(
        title="👑 HIÉRARCHIE BLOODS",
        description=(
            "• **OG (Original Gangster)** : Chef suprême\n"
            "• **Baby OG** : Bras droit\n"
            "• **Soldat** : Membre confirmé\n"
            "• **Rookie** : Nouveau membre en test\n"
            "• **Approche** : En cours de vérification"
        ),
        color=discord.Color.red()
    )
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="alliance", description="Affiche les alliances et les guerres en cours")
async def slash_alliance(interaction: discord.Interaction):
    embed = discord.Embed(
        title="🤝 DIPLOMATIE",
        color=discord.Color.dark_red()
    )
    embed.add_field(name="Alliés", value="Aucune alliance officielle pour le moment.", inline=False)
    embed.add_field(name="Ennemis", value="Ceux qui nous manquent de respect.", inline=False)
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="profil", description="Affiche ton profil au sein de la famille")
async def slash_profil(interaction: discord.Interaction):
    member = interaction.user
    embed = discord.Embed(
        title=f"👤 PROFIL DE {member.display_name}",
        color=discord.Color.red(),
        timestamp=datetime.now()
    )
    if member.avatar:
        embed.set_thumbnail(url=member.avatar.url)
    embed.add_field(name="Status", value="Membre de la famille", inline=True)

    if isinstance(member, discord.Member) and member.joined_at:
        joined_at = member.joined_at.strftime("%d/%m/%Y")
    else:
        joined_at = "Inconnu"

    embed.add_field(name="Rejoint le", value=joined_at, inline=True)
    embed.set_footer(text="Une fois Blood, toujours Blood.")
    await interaction.response.send_message(embed=embed)

# ----- SLASH COMMANDES VOCALES -----

@bot.tree.command(name="mute_all", description="Mute tout le monde dans ton salon vocal actuel")
@app_commands.checks.has_permissions(mute_members=True)
async def mute_all(interaction: discord.Interaction):
    if not isinstance(interaction.user, discord.Member) or not interaction.user.voice or not interaction.user.voice.channel:
        return await interaction.response.send_message("❌ Tu dois être dans un salon vocal.", ephemeral=True)

    channel = interaction.user.voice.channel
    count = 0
    await interaction.response.defer(ephemeral=True)

    for member in channel.members:
        if member != interaction.user and not member.bot:
            try:
                await member.edit(mute=True)
                count += 1
            except Exception as e:
                logger.error(f"Erreur mute {member}: {e}")

    await interaction.followup.send(f"✅ {count} membres ont été mutés dans {channel.name}.")

@bot.tree.command(name="unmute_all", description="Démute tout le monde dans ton salon vocal actuel")
@app_commands.checks.has_permissions(mute_members=True)
async def unmute_all(interaction: discord.Interaction):
    if not isinstance(interaction.user, discord.Member) or not interaction.user.voice or not interaction.user.voice.channel:
        return await interaction.response.send_message("❌ Tu dois être dans un salon vocal.", ephemeral=True)

    channel = interaction.user.voice.channel
    count = 0
    await interaction.response.defer(ephemeral=True)

    for member in channel.members:
        if not member.bot:
            try:
                await member.edit(mute=False)
                count += 1
            except Exception as e:
                logger.error(f"Erreur unmute {member}: {e}")

    await interaction.followup.send(f"✅ {count} membres ont été démutés dans {channel.name}.")

# ----- FORMULAIRE MODAL -----
class Formulaire(Modal, title="Formulaire d'inscription"):
    nom = TextInput(label="Ton pseudo", placeholder="Ex: StanleyLeBoss", min_length=2, max_length=32)
    age = TextInput(label="Ton âge", placeholder="15", min_length=1, max_length=2)
    invitation = TextInput(label="Qui t'a invité ?", placeholder="Nom du staff", max_length=64)
    motivation = TextInput(label="Ta motivation", style=discord.TextStyle.long, min_length=10, max_length=800)

    async def on_submit(self, interaction: discord.Interaction):
        try:
            staff_channel = bot.get_channel(STAFF_CHANNEL_ID) or await bot.fetch_channel(STAFF_CHANNEL_ID)
            if not isinstance(staff_channel, (discord.TextChannel, discord.Thread)):
                await interaction.response.send_message("❌ Erreur salon staff.", ephemeral=True)
                return

            embed = discord.Embed(
                title="📝 Nouvelle candidature",
                description=f"Candidat : {interaction.user.mention} (`{interaction.user.id}`)",
                color=discord.Color.blue(),
                timestamp=datetime.now()
            )
            if interaction.user.avatar:
                embed.set_author(name=interaction.user.display_name, icon_url=interaction.user.avatar.url)

            embed.add_field(name="Pseudo", value=f"```\n{self.nom.value}\n```", inline=True)
            embed.add_field(name="Âge", value=f"```\n{self.age.value}\n```", inline=True)
            embed.add_field(name="Invité par", value=f"```\n{self.invitation.value}\n```", inline=False)
            embed.add_field(name="Motivation", value=f"```\n{self.motivation.value}\n```", inline=False)
            embed.set_footer(text=f"ID Système: {interaction.user.id}")

            await staff_channel.send(embed=embed, view=StaffActionView())
            await interaction.response.send_message("✅ Ton formulaire a été transmis !", ephemeral=True)
        except Exception as e:
            logger.error(f"Erreur soumission formulaire : {e}")

# ----- ACTIONS STAFF -----
class StaffActionView(View):
    def __init__(self):
        super().__init__(timeout=None)

    def extract_user_id(self, message: discord.Message) -> int:
        try:
            if message.embeds and message.embeds[0].footer and message.embeds[0].footer.text:
                return int(message.embeds[0].footer.text.replace("ID Système: ", ""))
        except:
            pass
        return 0

    @discord.ui.button(label="Accepter", style=discord.ButtonStyle.success, custom_id="staff:accept")
    async def accept(self, interaction: discord.Interaction, button: Button):
        if not interaction.message or not interaction.guild: return
        user_id = self.extract_user_id(interaction.message)
        member = interaction.guild.get_member(user_id) if user_id else None
        if not member: return await interaction.response.send_message("Membre introuvable.", ephemeral=True)

        try:
            role_rookie = interaction.guild.get_role(ROLE_ROOKIE_ID)
            role_verif = interaction.guild.get_role(ROLE_VERIF_ID)
            if role_verif: await member.remove_roles(role_verif)
            if role_rookie: await member.add_roles(role_rookie)

            embed = interaction.message.embeds[0]
            embed.color = discord.Color.green()
            embed.title = "✅ Candidature Acceptée"
            embed.add_field(name="Traité par", value=interaction.user.mention, inline=False)
            await interaction.message.edit(embed=embed, view=None)
            await interaction.response.send_message(f"✅ {member.mention} accepté.", ephemeral=True)
            try: await member.send(f"Ta candidature sur **{interaction.guild.name}** a été acceptée !")
            except: pass
        except Exception as e:
            logger.error(f"Erreur accept : {e}")

    @discord.ui.button(label="Refuser", style=discord.ButtonStyle.danger, custom_id="staff:reject")
    async def reject(self, interaction: discord.Interaction, button: Button):
        if not interaction.message or not interaction.guild: return
        user_id = self.extract_user_id(interaction.message)
        member = interaction.guild.get_member(user_id) if user_id else None
        try:
            if member:
                try: await member.send(f"Ta candidature sur **{interaction.guild.name}** a été refusée.")
                except: pass
                await member.kick(reason="Refus candidature.")
            embed = interaction.message.embeds[0]
            embed.color = discord.Color.red()
            embed.title = "❌ Candidature Refusée"
            embed.add_field(name="Traité par", value=interaction.user.mention, inline=False)
            await interaction.message.edit(embed=embed, view=None)
            await interaction.response.send_message("❌ Membre refusé.", ephemeral=True)
        except Exception as e:
            logger.error(f"Erreur reject : {e}")

    @discord.ui.button(label="Salon Vocal", style=discord.ButtonStyle.secondary, custom_id="staff:vocal")
    async def vocal(self, interaction: discord.Interaction, button: Button):
        if not interaction.message or not interaction.guild: return
        user_id = self.extract_user_id(interaction.message)
        member = interaction.guild.get_member(user_id) if user_id else None
        if not member: return
        form_channel = bot.get_channel(FORM_CHANNEL_ID) or await bot.fetch_channel(FORM_CHANNEL_ID)
        if isinstance(form_channel, (discord.TextChannel, discord.Thread)):
            await form_channel.send(f"📢 {member.mention}, merci de te rendre en salon vocal !")
            await interaction.response.send_message("✅ Notification envoyée.", ephemeral=True)

# ----- BOUTON D'OUVERTURE -----
class FormView(View):
    def __init__(self):
        super().__init__(timeout=None)
    @discord.ui.button(label="Remplir le formulaire", style=discord.ButtonStyle.success, custom_id="persistent:open_form")
    async def open_form(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_modal(Formulaire())

# ----- LANCEMENT -----
if __name__ == "__main__":
    if TOKEN:
        keep_alive()
        bot.run(TOKEN)
    else:
        logger.critical("TOKEN manquant !")
