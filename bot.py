import discord
from discord.ext import commands, tasks
from discord.ui import View, Button
import asyncio, json, os, re

# ---------------- CONFIG ----------------
intents = discord.Intents.default()
intents.members = True
intents.message_content = True

bot = commands.Bot(command_prefix='-', intents=intents, help_command=None)

LOGS_FILE = "logs_config.json"
WARNS_FILE = "warns.json"
TICKET_FILE = "tickets.json"
CLEAR_BACKUP = {}

# ---------------- CHARGER LES FICHIERS ----------------
log_channels = {}
warns_data = {}
ticket_data = {}

if os.path.exists(LOGS_FILE):
    with open(LOGS_FILE, "r") as f:
        log_channels = json.load(f)
if os.path.exists(WARNS_FILE):
    with open(WARNS_FILE, "r") as f:
        warns_data = json.load(f)
if os.path.exists(TICKET_FILE):
    with open(TICKET_FILE, "r") as f:
        ticket_data = json.load(f)

# ---------------- FONCTION DE LOGS ----------------
async def send_log(ctx_or_interaction, message: str):
    if isinstance(ctx_or_interaction, discord.Interaction):
        guild = ctx_or_interaction.guild
    else:
        guild = ctx_or_interaction.guild
    guild_id = str(guild.id)
    log_channel_id = log_channels.get(guild_id)
    log_channel = guild.get_channel(log_channel_id) if log_channel_id else None

    if not log_channel:
        log_channel = discord.utils.get(guild.text_channels, name="logs")
        if not log_channel:
            log_channel = await guild.create_text_channel("logs")
        log_channels[guild_id] = log_channel.id
        with open(LOGS_FILE, "w") as f:
            json.dump(log_channels, f, indent=4)

    embed = discord.Embed(title="📋 Journal d’action", description=message, color=discord.Color.blurple())
    embed.set_footer(text=f"Serveur : {guild.name}")
    await log_channel.send(embed=embed)

# ---------------- ÉVÉNEMENT DE CONNEXION ----------------
@bot.event
async def on_ready():
    print(f"✅ Bot connecté en tant que {bot.user}")
    await bot.change_presence(activity=discord.Game(name="-help pour voir les commandes"))

# ---------------- PANEL HELP ----------------
class HelpView(View):
    def __init__(self, ctx):
        super().__init__(timeout=180)
        self.ctx = ctx

    async def interaction_check(self, interaction: discord.Interaction):
        return interaction.user == self.ctx.author

    async def show_main(self, interaction):
        embed = discord.Embed(
            title="✨ Menu d’aide interactif",
            description=(
                "Clique sur un bouton pour voir les commandes de chaque catégorie :\n\n"
                "🛠️ Modération\n⚙️ Rôles\n🧹 Messages\n⚠️ Avertissements\n🔒 Salon\n🎫 Tickets\n📋 Logs"
            ),
            color=discord.Color.blurple()
        )
        embed.set_footer(text=f"Demandé par {self.ctx.author}", icon_url=self.ctx.author.display_avatar.url)
        await interaction.response.edit_message(embed=embed, view=self)

    @discord.ui.button(label="🛠️ Modération", style=discord.ButtonStyle.primary)
    async def moderation(self, interaction: discord.Interaction, button: Button):
        embed = discord.Embed(title="🛠️ Commandes de modération",
                              description="`-ban @/id [raison]`\n`-unban <id>`\n`-mute @membre <durée> [raison]`\n`-unmute @membre`\n`-bl @membre [raison]`",
                              color=discord.Color.red())
        await interaction.response.edit_message(embed=embed, view=self)

    @discord.ui.button(label="⚙️ Rôles", style=discord.ButtonStyle.secondary)
    async def roles(self, interaction: discord.Interaction, button: Button):
        embed = discord.Embed(title="⚙️ Commandes de rôles",
                              description="`-giveroles @membre @rôle`\n`-removeroles @membre @rôle`",
                              color=discord.Color.green())
        await interaction.response.edit_message(embed=embed, view=self)

    @discord.ui.button(label="🧹 Messages", style=discord.ButtonStyle.success)
    async def messages(self, interaction: discord.Interaction, button: Button):
        embed = discord.Embed(title="🧹 Commandes de gestion des messages",
                              description="`-clear <nombre>`\n`-unclear`",
                              color=discord.Color.teal())
        await interaction.response.edit_message(embed=embed, view=self)

    @discord.ui.button(label="⚠️ Avertissements", style=discord.ButtonStyle.danger)
    async def warns(self, interaction: discord.Interaction, button: Button):
        embed = discord.Embed(title="⚠️ Commandes d’avertissements",
                              description="`-warn @membre [raison]`\n`-infractions @membre`",
                              color=discord.Color.orange())
        await interaction.response.edit_message(embed=embed, view=self)

    @discord.ui.button(label="🔒 Salon", style=discord.ButtonStyle.blurple)
    async def salon(self, interaction: discord.Interaction, button: Button):
        embed = discord.Embed(title="🔒 Commandes de gestion des salons",
                              description="`-lock [#salon]`\n`-unlock [#salon]`",
                              color=discord.Color.blurple())
        await interaction.response.edit_message(embed=embed, view=self)

    @discord.ui.button(label="🎫 Tickets", style=discord.ButtonStyle.gray)
    async def tickets(self, interaction: discord.Interaction, button: Button):
        embed = discord.Embed(title="🎫 Commandes Ticket",
                              description="`-ticketsetup [#salon] [titre]`",
                              color=discord.Color.gold())
        await interaction.response.edit_message(embed=embed, view=self)

    @discord.ui.button(label="📋 Logs", style=discord.ButtonStyle.blurple)
    async def logs(self, interaction: discord.Interaction, button: Button):
        embed = discord.Embed(title="📋 Commandes de logs",
                              description="`-setlogs #salon`",
                              color=discord.Color.blue())
        await interaction.response.edit_message(embed=embed, view=self)

    @discord.ui.button(label="🔙 Retour au menu", style=discord.ButtonStyle.gray)
    async def back(self, interaction: discord.Interaction, button: Button):
        await self.show_main(interaction)

@bot.command()
async def help(ctx):
    view = HelpView(ctx)
    embed = discord.Embed(title="✨ Menu d’aide interactif",
                          description="Clique sur un bouton pour voir les commandes de chaque catégorie.",
                          color=discord.Color.blurple())
    embed.set_footer(text=f"Demandé par {ctx.author}", icon_url=ctx.author.display_avatar.url)
    await ctx.send(embed=embed, view=view)

# ---------------- COMMANDE BAN / UNBAN ----------------
@bot.command()
@commands.has_permissions(ban_members=True)
async def ban(ctx, member: discord.Member = None, *, reason="Aucune raison donnée"):
    if not member:
        return await ctx.send("❌ Utilisation : `-ban @membre [raison]`")
    await member.ban(reason=reason)
    await ctx.send(f"⛔ {member.mention} a été banni. Raison : {reason}")
    await send_log(ctx, f"**BAN** → {member} par {ctx.author}\nRaison : {reason}")

@bot.command()
@commands.has_permissions(ban_members=True)
async def unban(ctx, user: discord.User = None):
    if not user:
        return await ctx.send("❌ Utilisation : `-unban <id>`")
    banned_users = await ctx.guild.bans()
    for ban_entry in banned_users:
        if ban_entry.user.id == user.id:
            await ctx.guild.unban(user)
            await ctx.send(f"✅ {user} a été unban.")
            await send_log(ctx, f"**UNBAN** → {user} par {ctx.author}")
            return
    await ctx.send("⚠️ Utilisateur non banni.")

# ---------------- COMMANDE MUTE / UNMUTE ----------------
@bot.command()
@commands.has_permissions(kick_members=True)
async def mute(ctx, member: discord.Member = None, duration: str = None, *, reason="Aucune raison donnée"):
    if not member or not duration:
        return await ctx.send("❌ Utilisation : `-mute @membre <durée> [raison]`")
    mute_role = discord.utils.get(ctx.guild.roles, name="Muted")
    if not mute_role:
        mute_role = await ctx.guild.create_role(name="Muted")
        for channel in ctx.guild.text_channels:
            await channel.set_permissions(mute_role, send_messages=False)
    await member.add_roles(mute_role)
    await ctx.send(f"🔇 {member.mention} a été mute. Raison : {reason} Durée : {duration}")
    await send_log(ctx, f"**MUTE** → {member} par {ctx.author}\nRaison : {reason} Durée : {duration}")

    # Gestion temporaire
    match = re.match(r"(\d+)([mMjJ])", duration)
    if match:
        value, unit = match.groups()
        seconds = int(value) * 60 if unit.lower() == "m" else int(value) * 3600 * 24
        await asyncio.sleep(seconds)
        if mute_role in member.roles:
            await member.remove_roles(mute_role)
            await ctx.send(f"🔈 {member.mention} a été **unmute automatiquement** après {duration}.")

@bot.command()
@commands.has_permissions(kick_members=True)
async def unmute(ctx, member: discord.Member = None):
    if not member:
        return await ctx.send("❌ Utilisation : `-unmute @membre`")
    mute_role = discord.utils.get(ctx.guild.roles, name="Muted")
    if mute_role and mute_role in member.roles:
        await member.remove_roles(mute_role)
        await ctx.send(f"🔈 {member.mention} a été **unmute**.")
        await send_log(ctx, f"**UNMUTE** → {member} par {ctx.author}")
    else:
        await ctx.send("ℹ️ Ce membre n’est pas mute.")

# ---------------- COMMANDE BLACKLIST ----------------
@bot.command()
@commands.has_permissions(kick_members=True)
async def bl(ctx, user: discord.User = None, *, reason="Blacklist"):
    if not user:
        return await ctx.send("❌ Utilisation : `-bl @membre [raison]`")
    member = ctx.guild.get_member(user.id)
    if member:
        await member.kick(reason=reason)
        await ctx.send(f"⛔ {member} a été kick. Raison : {reason}")
        await send_log(ctx, f"**BLACKLIST** → {member} par {ctx.author}\nRaison : {reason}")
    else:
        await ctx.send("⚠️ Utilisateur introuvable sur le serveur.")

# ---------------- COMMANDE GIVEROL / REMOVEROLE ----------------
@bot.command()
@commands.has_permissions(manage_roles=True)
async def giveroles(ctx, member: discord.Member = None, role: discord.Role = None):
    if not member or not role:
        return await ctx.send("❌ Utilisation : `-giveroles @membre @rôle`")
    await member.add_roles(role)
    await ctx.send(f"🎖️ {member.mention} a reçu le rôle **{role.name}**.")
    await send_log(ctx, f"**GIVE ROLE** → {member} a reçu {role.name} par {ctx.author}")

@bot.command()
@commands.has_permissions(manage_roles=True)
async def removeroles(ctx, member: discord.Member = None, role: discord.Role = None):
    if not member or not role:
        return await ctx.send("❌ Utilisation : `-removeroles @membre @rôle`")
    await member.remove_roles(role)
    await ctx.send(f"🚫 {role.name} retiré à {member.mention}.")
    await send_log(ctx, f"**REMOVE ROLE** → {member} a perdu {role.name} par {ctx.author}")

# ---------------- COMMANDE CLEAR / UNCLEAR ----------------
@bot.command()
@commands.has_permissions(manage_messages=True)
async def clear(ctx, amount: int = None):
    if not amount or amount <= 0:
        return await ctx.send("❌ Utilisation : `-clear <nombre>`")
    messages = []
    async for msg in ctx.channel.history(limit=amount + 1):
        messages.append((msg.author.name, msg.content))
    CLEAR_BACKUP[ctx.channel.id] = messages[1:]
    deleted = await ctx.channel.purge(limit=amount + 1)
    await ctx.send(f"🧹 {len(deleted)-1} messages supprimés.", delete_after=5)
    await send_log(ctx, f"**CLEAR** → {ctx.author} a supprimé {len(deleted)-1} messages dans {ctx.channel.mention}")

@bot.command()
@commands.has_permissions(manage_messages=True)
async def unclear(ctx):
    backup = CLEAR_BACKUP.get(ctx.channel.id)
    if not backup:
        return await ctx.send("⚠️ Aucun message supprimé récemment.")
    content = "\n".join([f"**{a}** : {m}" for a, m in reversed(backup)])
    embed = discord.Embed(title="💬 Derniers messages supprimés :", description=content[:4000], color=discord.Color.orange())
    await ctx.send(embed=embed)
    await send_log(ctx, f"**UNCLEAR** → {ctx.author} a affiché les messages supprimés")

# ---------------- COMMANDE WARN / INFRACTIONS ----------------
@bot.command()
@commands.has_permissions(kick_members=True)
async def warn(ctx, member: discord.Member = None, *, reason="Aucune raison donnée"):
    if not member:
        return await ctx.send("❌ Utilisation : `-warn @membre [raison]`")
    guild_id = str(ctx.guild.id)
    user_id = str(member.id)
    warns_data.setdefault(guild_id, {}).setdefault(user_id, []).append(reason)
    with open(WARNS_FILE, "w") as f:
        json.dump(warns_data, f, indent=4)
    await ctx.send(f"⚠️ {member.mention} a reçu un avertissement : {reason}")
    await send_log(ctx, f"**WARN** → {member} par {ctx.author}\nRaison : {reason}")

@bot.command()
async def infractions(ctx, member: discord.Member = None):
    if not member:
        member = ctx.author
    guild_id = str(ctx.guild.id)
    user_id = str(member.id)
    warns = warns_data.get(guild_id, {}).get(user_id, [])
    if not warns:
        await ctx.send(f"✅ {member.mention} n’a aucun avertissement.")
    else:
        desc = "\n".join([f"{i+1}. {r}" for i, r in enumerate(warns)])
        embed = discord.Embed(title=f"⚠️ Infractions de {member}", description=desc, color=discord.Color.red())
        await ctx.send(embed=embed)

# ---------------- COMMANDE SETLOGS ----------------
@bot.command()
@commands.has_permissions(administrator=True)
async def setlogs(ctx, channel: discord.TextChannel = None):
    if not channel:
        return await ctx.send("❌ Utilisation : `-setlogs #salon`")
    log_channels[str(ctx.guild.id)] = channel.id
    with open(LOGS_FILE, "w") as f:
        json.dump(log_channels, f, indent=4)
    await ctx.send(f"✅ Salon de logs défini sur {channel.mention}")
    await send_log(ctx, f"**Salon de logs défini sur :** {channel.mention} par {ctx.author}")

# ---------------- COMMANDE LOCK / UNLOCK ----------------
@bot.command()
@commands.has_permissions(manage_channels=True)
async def lock(ctx, channel: discord.TextChannel = None):
    channel = channel or ctx.channel
    await channel.set_permissions(ctx.guild.default_role, send_messages=False)
    await ctx.send(f"🔒 {channel.mention} est maintenant verrouillé.")
    await send_log(ctx, f"**LOCK** → {channel.mention} par {ctx.author}")

@bot.command()
@commands.has_permissions(manage_channels=True)
async def unlock(ctx, channel: discord.TextChannel = None):
    channel = channel or ctx.channel
    await channel.set_permissions(ctx.guild.default_role, send_messages=True)
    await ctx.send(f"🔓 {channel.mention} est maintenant déverrouillé.")
    await send_log(ctx, f"**UNLOCK** → {channel.mention} par {ctx.author}")

# ---------------- COMMANDE TICKETSETUP ----------------
class TicketView(View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(Button(label="🎫 Ouvrir un ticket", style=discord.ButtonStyle.green, custom_id="open_ticket"))

@bot.command()
@commands.has_permissions(manage_channels=True)
async def ticketsetup(ctx, channel: discord.TextChannel = None, *, title="Support"):
    channel = channel or ctx.channel
    view = TicketView()
    embed = discord.Embed(title=title, description="Clique sur le bouton pour ouvrir un ticket.", color=discord.Color.green())
    msg = await channel.send(embed=embed, view=view)
    ticket_data[str(ctx.guild.id)] = {"channel": channel.id, "message": msg.id}
    with open(TICKET_FILE, "w") as f:
        json.dump(ticket_data, f, indent=4)
    await ctx.send(f"✅ Panel ticket créé dans {channel.mention}")

@bot.event
async def on_interaction(interaction: discord.Interaction):
    if interaction.type != discord.InteractionType.component:
        return
    if interaction.data["custom_id"] == "open_ticket":
        guild_id = str(interaction.guild.id)
        overwrites = {
            interaction.guild.default_role: discord.PermissionOverwrite(read_messages=False),
            interaction.user: discord.PermissionOverwrite(read_messages=True, send_messages=True)
        }
        category = discord.utils.get(interaction.guild.categories, name="Tickets")
        if not category:
            category = await interaction.guild.create_category("Tickets")
        ticket_channel = await interaction.guild.create_text_channel(f"ticket-{interaction.user.name}", category=category, overwrites=overwrites)
        await ticket_channel.send(f"{interaction.user.mention} ton ticket est ouvert ! Un modérateur arrivera bientôt.")
        await interaction.response.send_message(f"✅ Ton ticket a été créé : {ticket_channel.mention}", ephemeral=True)
        await send_log(interaction, f"**TICKET** → {interaction.user} a ouvert {ticket_channel.mention}")

# ---------------- DEMARRAGE ----------------
bot.run("MTQzMDYzNzk4NzI5MjY0MzQwOA.GpHqjI.3bqMtyTGKsKScjuqOdH6Nf6jO2jI_5D3VRxveg")

