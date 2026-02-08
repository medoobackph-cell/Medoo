import discord
from discord.ext import commands
import aiohttp
import io
import asyncio

import sys

# Fix unicode output on Windows
sys.stdout.reconfigure(encoding='utf-8')

import json
import os

CONFIG_FILE = "channels.json"

def load_config():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r") as f:
                return {int(k): int(v) for k, v in json.load(f).items()}
        except Exception as e:
            print(f"Error loading config: {e}")
            return {}
    return {
        1468330323539529853: 1468330373329977374,
    }

def save_config(mapping):
    try:
        with open(CONFIG_FILE, "w") as f:
            json.dump(mapping, f, indent=4)
    except Exception as e:
        print(f"Error saving config: {e}")

TOKEN = "MTQ2ODM4Mjk4NzI2NjgxODEwMA.G2SG0Y.azulk5YLosYcGVp4oumo91buVbabRbZpB_S9EQ"

# رابط الفاصل بين كل زوج صور
SEPARATOR_URL = "https://media.discordapp.net/attachments/1467743061223145565/1468381368475189308/Gemini_Generated_Image_z7hdltz7hdltz7hd-removebg-preview_2.png?ex=6983d037&is=69827eb7&hm=70ca9d0906bc09a4648cf60d901f6a86916737855f4fdeaaf73c742bcc4dccc4&=&format=webp&quality=lossless"

# خريطة القنوات (المصدر: الهدف)
# يتم تحميلها من الملف أو استخدام الافتراضي
CHANNEL_MAPPING = load_config()
# حفظ الإعدادات الأولية لو الملف مش موجود
if not os.path.exists(CONFIG_FILE):
    save_config(CHANNEL_MAPPING)

GREET_FILE = "greet.json"

GREET_CHANNEL_ID = None
GREET_MESSAGE = "wlc in maur"

# تحميل إعدادات الترحيب
if os.path.exists(GREET_FILE):
    try:
        with open(GREET_FILE, "r") as f:
            data = json.load(f)
            GREET_CHANNEL_ID = data.get("channel_id")
            GREET_MESSAGE = data.get("message", "wlc in maur")
    except:
        pass

def save_greet_config():
    with open(GREET_FILE, "w") as f:
        json.dump({"channel_id": GREET_CHANNEL_ID, "message": GREET_MESSAGE}, f)

intents = discord.Intents.default()
intents.message_content = True
intents.members = True # تفعيل استقبال الأعضاء الجدد

# تعطيل أمر المساعدة الافتراضي لاستبداله
bot = commands.Bot(command_prefix="!", intents=intents, help_command=None)

@bot.command(name='greet')
@commands.has_permissions(administrator=True)
async def set_greet_channel(ctx):
    """تفعيل أو تعطيل الترحيب في الروم الحالية"""
    global GREET_CHANNEL_ID
    
    if GREET_CHANNEL_ID == ctx.channel.id:
        GREET_CHANNEL_ID = None
        save_greet_config()
        await ctx.send(f"🚫 **تم تعطيل الترحيب في هذه الروم:** {ctx.channel.mention}")
    else:
        GREET_CHANNEL_ID = ctx.channel.id
        save_greet_config()
        await ctx.send(f"✅ **تم تفعيل الترحيب في هذه الروم:** {ctx.channel.mention}\nسيتم حذف رسالة الترحيب تلقائياً بعد 3 ثواني.")

@bot.command(name='setgreet')
@commands.has_permissions(administrator=True)
async def set_greet_message(ctx, *, message: str):
    """تغيير رسالة الترحيب"""
    global GREET_MESSAGE
    GREET_MESSAGE = message
    save_greet_config()
    await ctx.send(f"✅ **تم تغيير رسالة الترحيب إلى:**\n`{message} [MemberMention]`")

@bot.event
async def on_member_join(member):
    if GREET_CHANNEL_ID:
        channel = bot.get_channel(GREET_CHANNEL_ID)
        if channel:
            try:
                msg = await channel.send(f"{GREET_MESSAGE} {member.mention}")
                await asyncio.sleep(3)
                await msg.delete()
            except Exception as e:
                print(f"Error sending welcome: {e}")

# قاموس لتخزين روابط الصور لكل روم مصدر
# {source_id: [url1, url2, ...]}
image_queues = {}

@bot.event
async def on_ready():
    print(f"✅ Bot logged in as {bot.user}")
    print(f"📦 Discord.py Version: {discord.__version__}")
    print("------------------------------")
    # تغيير حالة البوت
    await bot.change_presence(activity=discord.Activity(type=discord.ActivityType.playing, name="Dev by Thanos & Stitch"))

@bot.command(name='help')
async def help_command(ctx):
    """يعرض رسالة المساعدة مع القنوات المربوطة"""
    
    # تحضير قائمة القنوات المربوطة
    mapping_text = ""
    if CHANNEL_MAPPING:
        for src, tgt in CHANNEL_MAPPING.items():
            mapping_text += f"🔹 <#{src}> ➡️ <#{tgt}>\n"
    else:
        mapping_text = "📭 لا توجد قنوات مربوطة حالياً."

    embed = discord.Embed(
        title="🤖 Paris Tool Help",
        description="شرح كيفية استخدام البوت والأوامر المتاحة",
        color=0x3498db
    )
    
    embed.add_field(
        name="� **القنوات المربوطة حالياً**",
        value=mapping_text,
        inline=False
    )
    
    embed.add_field(
        name="�📥 **كيف يعمل البوت؟**",
        value="1. قم بإرسال (أو تحويل Forward) الصور في أي روم مصدر مضاف في القائمة أعلاه.\n"
              "2. سيقوم البوت بتجميع الصور وإرسالها أزواج للروم الهدف.\n"
              "3. يتم وضع فاصل وزرار تلقائي بين كل زوج.",
        inline=False
    )
    
    embed.add_field(
        name="⚙️ **أوامر الإدارة**",
        value="`!add <src> <target>` : إضافة ربط جديد\n"
              "`!remove <src>` : حذف ربط\n"
              "`!list` : عرض القنوات المربوطة\n"
              "`!queue` : عرض الانتظار\n"
              "`!clear` : مسح الانتظار\n"
              "`!greet` : تفعيل/تعطيل الترحيب هنا\n"
              "`!setgreet <message>` : تغيير رسالة الترحيب\n",

        inline=False
    )
    
    embed.set_footer(text="Paris Tool Bot • Dev by Thanos & Stitch")
    
    await ctx.send(embed=embed)

@bot.command(name='add')
@commands.has_permissions(administrator=True)
async def add_pair(ctx, source_id: int, target_id: int):
    """إضافة زوج جديد من القنوات (Add Pair)"""
    CHANNEL_MAPPING[source_id] = target_id
    save_config(CHANNEL_MAPPING)
    await ctx.send(f"✅ **تم إضافة الربط بنجاح!**\nالمصدر: `<#{source_id}>` ➡️ الهدف: `<#{target_id}>`")

@bot.command(name='remove')
@commands.has_permissions(administrator=True)
async def remove_pair(ctx, source_id: int):
    """حذف زوج قنوات (Remove Pair)"""
    if source_id in CHANNEL_MAPPING:
        del CHANNEL_MAPPING[source_id]
        save_config(CHANNEL_MAPPING)
        await ctx.send(f"🗑️ **تم حذف الربط للمصدر:** `<#{source_id}>`")
    else:
        await ctx.send("❌ هذا المصدر غير موجود في القائمة.")

@bot.command(name='list')
@commands.has_permissions(administrator=True)
async def list_pairs(ctx):
    """عرض قائمة الأزواج المربوطة (List Pairs)"""
    if not CHANNEL_MAPPING:
        await ctx.send("📭 **لا توجد قنوات مربوطة حالياً.**")
        return

    desc = ""
    for src, tgt in CHANNEL_MAPPING.items():
        desc += f"🔹 <#{src}> ➡️ <#{tgt}>\n"

    embed = discord.Embed(title="🔗 Channel Mapping List", description=desc, color=0x2ecc71)
    await ctx.send(embed=embed)

@bot.command(name='queue')
async def check_queue(ctx):
    """يعرض عدد الصور في الانتظار للروم الحالية"""
    if ctx.channel.id in CHANNEL_MAPPING:
        queue = image_queues.get(ctx.channel.id, [])
        await ctx.send(f"🗳️ **عدد الصور في انتظار هذه الروم:** `{len(queue)}`")
    else:
        await ctx.send("❌ هذه الروم ليست في قائمة المصادر.")

@bot.command(name='clear')
async def clear_queue(ctx):
    """يمسح قائمة الانتظار للروم الحالية"""
    if ctx.channel.id in CHANNEL_MAPPING:
        image_queues[ctx.channel.id] = []
        await ctx.send("🗑️ **تم مسح قائمة الانتظار لهذه الروم بنجاح!**")
    else:
        await ctx.send("❌ هذه الروم ليست في قائمة المصادر.")

async def download_image(url):
    """تحميل الصورة وتحويلها لملف discord"""
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as resp:
                if resp.status != 200:
                    return None
                data = await resp.read()
                return io.BytesIO(data)
    except Exception as e:
        print(f"Error downloading image: {e}")
        return None

async def process_queue(source_id):
    """معالجة القائمة الخاصة بروم مصدر معين"""
    if source_id not in CHANNEL_MAPPING:
        return

    target_id = CHANNEL_MAPPING[source_id]
    target_channel = bot.get_channel(target_id)
    
    if not target_channel:
        print(f"❌ Error: Target channel {target_id} not found!")
        return

    # التأكد من وجود القائمة
    if source_id not in image_queues:
        image_queues[source_id] = []
        
    queue = image_queues[source_id]

    # طالما فيه صورتين أو أكتر في القائمة الخاصة دي
    while len(queue) >= 2:
        # أخذ أول رابطين (FIFO)
        url1 = queue.pop(0)
        url2 = queue.pop(0)
        
        try:
            print(f"⏳ Downloading images for Source {source_id} -> Target {target_id}...")
            # تحميل الصور
            img1_data = await download_image(url1)
            img2_data = await download_image(url2)
            
            if img1_data and img2_data:
                files = [
                    discord.File(img1_data, filename="image1.png"),
                    discord.File(img2_data, filename="image2.png")
                ]
                
                # إرسال الصور
                print("📤 Sending batch...")
                # إنشاء زر برابط
                view = discord.ui.View()
                view.add_item(discord.ui.Button(label="Maúr", url="https://discord.com/channels/1419296516199419988/1467911823301935290"))
                
                await target_channel.send(files=files, view=view)
                # إرسال الفاصل
                await target_channel.send(SEPARATOR_URL)
                print(f"✅ Sent batch of 2 images. Remaining in queue for this channel: {len(queue)}")
            else:
                print("❌ Failed to download one or more images.")
                
        except Exception as e:
            print(f"❌ Error sending images: {e}")

async def extract_images(message, bot):
    images = []

    # 1. Direct Attachments
    for att in message.attachments:
        if att.content_type and att.content_type.startswith("image/"):
            images.append(att.url)

    # 2. Embeds
    for embed in message.embeds:
        if embed.image:
            images.append(embed.image.url)
        if embed.thumbnail:
            images.append(embed.thumbnail.url)

    # 3. Snapshots (First priority for forwards)
    if hasattr(message, 'snapshots') and message.snapshots:
        for snap in message.snapshots:
            for att in getattr(snap, 'attachments', []):
                if att.content_type and att.content_type.startswith("image/"):
                    images.append(att.url)
            for embed in getattr(snap, 'embeds', []):
                if embed.image:
                    images.append(embed.image.url)
                if embed.thumbnail:
                    images.append(embed.thumbnail.url)

    # 4. Check Reference (Forwards / Replies)
    # Always check reference if it exists, as it might contain the actual images (Forwarding)
    if message.reference:
        try:
            # Try to get the resolved message from cache
            ref_msg = message.reference.resolved
            
            # If not in cache, fetch it
            if not ref_msg:
                channel = bot.get_channel(message.reference.channel_id)
                if channel:
                    try:
                        ref_msg = await channel.fetch_message(message.reference.message_id)
                    except discord.errors.NotFound:
                        ref_msg = None
            
            # Recursively extract from the referenced message
            if ref_msg:
                # Manually extract from ref_msg (don't recurse async to avoid complexity)
                for att in ref_msg.attachments:
                    if att.content_type and att.content_type.startswith("image/"):
                        images.append(att.url)
                for embed in ref_msg.embeds:
                    if embed.image:
                        images.append(embed.image.url)
                    if embed.thumbnail:
                        images.append(embed.thumbnail.url)
                        
        except Exception as e:
            print(f"Error fetching reference: {e}")

    return images

@bot.event
async def on_message(message):
    if message.author.bot:
        return

    # لو الرسالة في إحدى رومات المصدر
    if message.channel.id in CHANNEL_MAPPING:
        # استخراج الصور
        urls = await extract_images(message, bot)
        
        if urls:
            # التأكد من تهيئة القائمة لهذه الروم
            if message.channel.id not in image_queues:
                image_queues[message.channel.id] = []
            
            count = 0
            for url in urls:
                image_queues[message.channel.id].append(url)
                count += 1
            
            if count > 0:
                print(f"📥 Received {count} new images in Source {message.channel.id}. Queue size: {len(image_queues[message.channel.id])}")
                # محاولة معالجة القائمة الخاصة بهذه الروم
                await process_queue(message.channel.id)

    await bot.process_commands(message)





bot.run(TOKEN)
