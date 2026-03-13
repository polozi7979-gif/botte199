import base64
import io
from aiogram import Bot

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB

async def file_to_base64(bot: Bot, file_id: str) -> str:
    """
    Downloads a file from Telegram, checks size, and converts to base64 string.
    Raises ValueError if file is too large.
    """
    file_info = await bot.get_file(file_id)
    
    if file_info.file_size and file_info.file_size > MAX_FILE_SIZE:
        raise ValueError("File too large (max 5MB)")

    file_io = io.BytesIO()
    await bot.download_file(file_info.file_path, file_io)
    file_bytes = file_io.getvalue()
    
    return base64.b64encode(file_bytes).decode('utf-8')

#@gczgewckkx

def base64_to_bytes(b64str: str) -> bytes:
    """
    Decodes a base64 string to bytes.
    """
    return base64.b64decode(b64str)
