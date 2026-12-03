import os
import sqlite3
from datetime import datetime, timezone

import discord
from discord import app_commands
from discord.ext import commands

TOKEN = os.getenv("DISCORD_TOKEN")
DB_PATH = os.getenv("DB_PATH", "requests.db")

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)


def db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            guild_id INTEGER NOT NULL,
            requester_id INTEGER NOT NULL,
            enemy TEXT NOT NULL,
            target TEXT NOT NULL,
            progress INTEGER NOT NULL DEFAULT 0,
            status TEXT NOT NULL DEFAULT '受付中',
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    return conn


@bot.event
async def on_ready():
    try:
        synced = await bot.tree.sync()
        print(f"Logged in as {bot.user}; synced {len(synced)} commands")
    except Exception as exc:
        print(f"Command sync failed: {exc}")


@bot.tree.command(name="request", description="強敵周回の依頼を登録します")
@app_commands.describe(enemy="強敵の名前", target="目標（例：完凸、あと5体）")
async def request_cmd(interaction: discord.Interaction, enemy: str, target: str):
    conn = db()
    cur = conn.execute(
        "INSERT INTO requests (guild_id, requester_id, enemy, target, created_at) VALUES (?, ?, ?, ?, ?)",
        (interaction.guild_id, interaction.user.id, enemy[:80], target[:100],
         datetime.now(timezone.utc).isoformat())
    )
    request_id = cur.lastrowid
    conn.commit()
    conn.close()
    await interaction.response.send_message(
        f"依頼 #{request_id} を登録しました。\n強敵：**{discord.utils.escape_markdown(enemy)}**\n目標：**{discord.utils.escape_markdown(target)}**\n進捗：0",
        ephemeral=False
    )


@bot.tree.command(name="requests", description="このサーバーの依頼一覧を表示します")
async def requests_cmd(interaction: discord.Interaction):
    conn = db()
    rows = conn.execute(
        "SELECT id, enemy, target, progress, status FROM requests WHERE guild_id=? ORDER BY id DESC LIMIT 15",
        (interaction.guild_id,)
    ).fetchall()
    conn.close()
    if not rows:
        await interaction.response.send_message("まだ依頼はありません。", ephemeral=True)
        return
    lines = [
        f"**#{r[0]}** {discord.utils.escape_markdown(r[1])} — {discord.utils.escape_markdown(r[2])}｜進捗 {r[3]}｜{r[4]}"
        for r in rows
    ]
    await interaction.response.send_message("\n".join(lines))


@bot.tree.command(name="progress", description="依頼の進捗数を更新します")
@app_commands.describe(request_id="依頼番号", count="現在の進捗数")
async def progress_cmd(interaction: discord.Interaction, request_id: int, count: app_commands.Range[int, 0, 999999]):
    conn = db()
    cur = conn.execute(
        "UPDATE requests SET progress=? WHERE id=? AND guild_id=? AND status='受付中'",
        (count, request_id, interaction.guild_id)
    )
    conn.commit()
    changed = cur.rowcount
    conn.close()
    if changed:
        await interaction.response.send_message(f"依頼 #{request_id} の進捗を **{count}** に更新しました。")
    else:
        await interaction.response.send_message("受付中の依頼が見つかりません。番号を確認してください。", ephemeral=True)


@bot.tree.command(name="complete", description="依頼を完了にします")
@app_commands.describe(request_id="依頼番号")
async def complete_cmd(interaction: discord.Interaction, request_id: int):
    conn = db()
    cur = conn.execute(
        "UPDATE requests SET status='完了' WHERE id=? AND guild_id=? AND status='受付中'",
        (request_id, interaction.guild_id)
    )
    conn.commit()
    changed = cur.rowcount
    conn.close()
    if changed:
        await interaction.response.send_message(f"🎉 依頼 #{request_id} を完了にしました！")
    else:
        await interaction.response.send_message("受付中の依頼が見つかりません。番号を確認してください。", ephemeral=True)


if not TOKEN:
    raise RuntimeError("環境変数 DISCORD_TOKEN が設定されていません。")
bot.run(TOKEN)
