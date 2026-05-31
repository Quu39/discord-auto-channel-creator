import os
import discord
from discord.ext import commands
from dotenv import load_dotenv

# .env ファイルから環境変数を読み込む
load_dotenv()

# 安全に環境変数から取得（コード内には直接書かない）
TOKEN = os.getenv('DISCORD_TOKEN')
SERVER_ID = int(os.getenv('SERVER_ID'))
CATEGORY_ID = int(os.getenv('CATEGORY_ID'))

intents = discord.Intents.default()
intents.members = True
intents.message_content = True 

bot = commands.Bot(command_prefix='!', intents=intents)

@bot.event
async def on_ready():
    print(f'ログインしました: {bot.user}')
    print(f'監視対象サーバーID: {SERVER_ID}')
    print('準備完了！Discordで !make と打ってテストしてください。')

# --- 機能1：入室した瞬間に自動作成 ---
@bot.event
async def on_member_join(member):
    await create_personal_channel(member)

# --- 機能2：コマンドで手動作成（テスト用） ---
@bot.command()
async def make(ctx):
    await create_personal_channel(ctx.author)
    await ctx.send("チャンネル作成を試みました！黒い画面にエラーが出ていないか確認してください。")

# --- 共通のチャンネル作成処理 ---
async def create_personal_channel(member):
    guild = member.guild
    
    if guild.id != SERVER_ID:
        print(f"ID不一致: このサーバー({guild.id})は対象外です")
        return

    channel_name = f"{member.display_name}"
    category = guild.get_channel(CATEGORY_ID)

    if category is None:
        print(f"エラー: カテゴリーID {CATEGORY_ID} が見つかりません。")

    overwrites = {
        guild.default_role: discord.PermissionOverwrite(read_messages=True, send_messages=False),
        member: discord.PermissionOverwrite(read_messages=True, send_messages=True),
        guild.me: discord.PermissionOverwrite(read_messages=True, send_messages=True)
    }

    try:
        existing = discord.utils.get(guild.text_channels, name=channel_name.lower())
        if existing:
            print(f"{channel_name} は既にあります")
            return

        await guild.create_text_channel(
            name=channel_name,
            overwrites=overwrites,
            category=category
        )
        print(f"{member.name} のチャンネルを作成成功")

    except Exception as e:
        print(f"エラーが発生しました: {e}")

bot.run(TOKEN)