import discord
from discord.ext import commands
from dotenv import load_dotenv
import os
import yt_dlp
import asyncio

#Setup
intents = discord.Intents.default()
intents.message_content = True        

FFMPEG_OPTIONS = {
    'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5',
    'options': '-vn'
}

bot = commands.Bot(command_prefix="!", intents=intents)

queue = []
voice_client = None
repeat = False

@bot.event
async def on_read():
    print(f"Logged in as {bot.user}!")

@bot.command()
async def ping(ctx):
    await ctx.send(f"Pong!")

@bot.command()
async def hello(ctx):
    await ctx.send(f"Hello, {ctx.author.name}!")

@bot.command()
async def join(ctx):
    global voice_client
    if ctx.author.voice:
        voice_client = await ctx.author.voice.channel.connect()
        await ctx.send(f"Joined channel: {ctx.author.voice.channel}!", delete_after=600)
    else:
        await ctx.send(f"Couldnt find channel!", delete_after=600)

@bot.command()
async def leave(ctx):
    if ctx.voice_client:
        await ctx.voice_client.disconnect()
        await ctx.send(f"Disconnected from: {ctx.voice_client.channel}!", delete_after=600)
    else:
        await ctx.send(f"No active channel!", delete_after=600)

@bot.command()
async def play(ctx, *, search):
    if not ctx.voice_client:
        await ctx.invoke(bot.get_command('join'))

    ydl_options = {
        'format': 'bestaudio',
        'quiet': True,
    }     

    with yt_dlp.YoutubeDL(ydl_options) as ydl:
        info = ydl.extract_info(f"ytsearch:{search}", download=False)   

    url = info['entries'][0]['url']
    title = info['entries'][0]['title']

    queue.append({"url": url, "title": title})

    if not voice_client.is_playing():
        song = queue[0]
        source = discord.PCMVolumeTransformer(
            discord.FFmpegPCMAudio(song["url"], **FFMPEG_OPTIONS), volume=0.1
        )
        voice_client.play(source, after=play_next)
        await ctx.send(f"Now playing: {title}", delete_after=600)
    else:
        await ctx.send(f"Added to queue: {title}", delete_after=600)

@bot.command()
async def pause(ctx):
    if ctx.voice_client.is_playing():
        await ctx.voice_client.pause()
        await ctx.send(f"Paused current song", delete_after=600)
    else:
        await ctx.send(f"Nothing is playing", delete_after=600)

@bot.command()
async def resume(ctx):
    if ctx.voice_client.is_paused():
        await ctx.voice_client.resume()
        await ctx.send("Resuming current song", delete_after=600)
    else:
        await ctx.send("No song is paused", delete_after=600)

def play_next(error):
    global repeat
    if not repeat:
        if queue:
            queue.pop(0)
    repeat = False
    if queue:
        song = queue[0]
        source = discord.PCMVolumeTransformer(
            discord.FFmpegPCMAudio(song["url"], **FFMPEG_OPTIONS), volume=0.1
        )
        voice_client.play(source, after=play_next)

@bot.command()
async def skip(ctx):
    if voice_client.is_playing():
        voice_client.stop()
        await ctx.send(f"Skipped", delete_after=600)
    else:
        await ctx.send(f"Nothing is playing", delete_after=600)

@bot.command()
async def replay(ctx):
    global repeat
    if voice_client.is_playing():
        repeat = True
        voice_client.stop()
        await ctx.send(f"Replaying", delete_after=600)
    else:
        await ctx.send(f"No Song playing", delete_after=600)
        
        
load_dotenv()
bot.run(os.getenv("DISCORD_TOKEN"))