import discord
import random
import json
import os
from funciones import gen_pass

# ---------- CONFIGURACIÓN ----------
intents = discord.Intents.default()
intents.message_content = True
intents.members = True  # para mostrar nombres en el ranking
client = discord.Client(intents=intents)

PUNTUACIONES_FILE = "puntuaciones.json"

# Cargar puntuaciones guardadas
if os.path.exists(PUNTUACIONES_FILE):
    with open(PUNTUACIONES_FILE, "r") as f:
        puntuaciones = json.load(f)
else:
    puntuaciones = {}

def guardar_puntuaciones():
    """Guarda las puntuaciones en un archivo JSON"""
    with open(PUNTUACIONES_FILE, "w") as f:
        json.dump(puntuaciones, f, indent=4)

def obtener_top5():
    """Devuelve una lista [(user_id, puntos), ...] con el Top 5"""
    return sorted(puntuaciones.items(), key=lambda x: x[1], reverse=True)[:5]

async def mostrar_ranking(channel):
    """Envía el Top 5 jugadores al canal"""
    if not puntuaciones:
        await channel.send("🏆 Aún no hay jugadores en el ranking.")
        return

    top_jugadores = obtener_top5()
    ranking_texto = "🏆 **Top 5 jugadores** 🏆\n\n"

    for i, (user_id, puntos) in enumerate(top_jugadores, start=1):
        try:
            usuario = await client.fetch_user(int(user_id))
            nombre = usuario.name
        except:
            nombre = f"Jugador {user_id}"
        medalla = ["🥇", "🥈", "🥉", "🎖️", "🏅"][i - 1]
        ranking_texto += f"{medalla} **{nombre}** — {puntos} puntos\n"

    await channel.send(ranking_texto)

# ---------- EVENTOS DEL BOT ----------
@client.event
async def on_ready():
    print(f'✅ Bot iniciado correctamente como {client.user}')

@client.event
async def on_message(message):
    if message.author == client.user:
        return

    content = message.content.lower()
    user_id = str(message.author.id)

    # Guardar ranking antes de cualquier cambio
    ranking_antes = [r[0] for r in obtener_top5()]

    # ---------- COMANDO HELP ----------
    if content.startswith('#help'):
        await message.channel.send(
            "**🎮 Comandos disponibles:**\n"
            "🔹 `#help` — Muestra esta ayuda\n"
            "🔹 `#nueva contraseña` — Genera una contraseña aleatoria\n"
            "🔹 `#moneda [cara/cruz]` — Juega a lanzar una moneda 🪙\n"
            "🔹 `#dados` — Batalla de dados contra el bot 🎲\n"
            "🔹 `#puntuacion` — Muestra tu puntuación total 📊\n"
            "🔹 `#ranking` — Muestra el top 5 de jugadores 🏆"
        )
        return

    # ---------- COMANDO NUEVA CONTRASEÑA ----------
    if content.startswith('#nueva contraseña'):
        password = gen_pass(10)
        await message.channel.send(f'🔐 Tu nueva contraseña es: **{password}**')
        return

    # ---------- COMANDO MONEDA ----------
    if content.startswith('#moneda'):
        partes = content.split()
        if len(partes) != 2 or partes[1] not in ['cara', 'cruz']:
            await message.channel.send("❌ Usa el comando correctamente: `#moneda cara` o `#moneda cruz`")
            return

        eleccion_usuario = partes[1]
        resultado = random.choice(['cara', 'cruz'])
        puntuaciones.setdefault(user_id, 0)

        if eleccion_usuario == resultado:
            puntuaciones[user_id] += 1
            texto = f'🪙 ¡Salió **{resultado}**! 🎉 Has ganado.\n📈 Puntuación: **{puntuaciones[user_id]}**'
        else:
            puntuaciones[user_id] -= 1
            texto = f'🪙 Salió **{resultado}** 😢 Has perdido.\n📉 Puntuación: **{puntuaciones[user_id]}**'

        guardar_puntuaciones()
        await message.channel.send(texto)

    # ---------- COMANDO BATALLA DE DADOS ----------
    elif content.startswith('#dados'):
        puntuaciones.setdefault(user_id, 0)

        await message.channel.send("🎲 *Lanzando los dados...*")
        dado_usuario = random.randint(1, 6)
        dado_bot = random.randint(1, 6)

        await message.channel.send(
            f"👤 Tú sacaste: **{dado_usuario}** 🎲\n🤖 El bot sacó: **{dado_bot}** 🎲"
        )

        if dado_usuario > dado_bot:
            puntuaciones[user_id] += 2
            resultado = "🏆 ¡Ganaste la batalla! +2 puntos"
        elif dado_usuario < dado_bot:
            puntuaciones[user_id] -= 1
            resultado = "😢 El bot gana esta vez... -1 punto"
        else:
            resultado = "🤝 ¡Empate! Nadie gana puntos"

        guardar_puntuaciones()
        await message.channel.send(f"{resultado}\n📊 Puntuación actual: **{puntuaciones[user_id]}**")

    # ---------- COMANDO PUNTUACIÓN ----------
    elif content.startswith('#puntuacion'):
        puntos = puntuaciones.get(user_id, 0)
        await message.channel.send(f'📊 {message.author.mention}, tu puntuación actual es: **{puntos}**')
        return

    # ---------- COMANDO RANKING ----------
    elif content.startswith('#ranking'):
        await mostrar_ranking(message.channel)
        return

    # ---------- COMANDO DESCONOCIDO ----------
    elif content.startswith('#'):
        await message.channel.send("❌ Ese comando no existe. Usa `#help` para ver los disponibles.")
        return

    # ---------- DETECCIÓN DE CAMBIOS EN EL RANKING ----------
    ranking_despues = [r[0] for r in obtener_top5()]
    if ranking_despues != ranking_antes:
        await message.channel.send("📢 **¡Nuevo cambio en el ranking!** 🏅\n")
        await mostrar_ranking(message.channel)

client.run("")
