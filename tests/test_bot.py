import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, Mock, patch

from telegram import InlineKeyboardMarkup
from telegram.ext import CallbackQueryHandler, CommandHandler

import bot


class StartPhotoTests(unittest.TestCase):
    def test_start_photo_exists(self):
        self.assertTrue(bot.START_PHOTO_PATH.is_file())


class StartHandlerTests(unittest.IsolatedAsyncioTestCase):
    async def test_send_start_sends_photo_with_caption_and_buttons(self):
        with tempfile.TemporaryDirectory() as directory:
            photo_path = Path(directory) / "start.jpg"
            photo_path.write_bytes(b"test-image")
            message = Mock()
            message.reply_photo = AsyncMock()

            await bot.send_start(message, photo_path)

        message.reply_photo.assert_awaited_once()
        kwargs = message.reply_photo.await_args.kwargs
        self.assertEqual(kwargs["caption"], bot.START_CAPTION)
        markup = kwargs["reply_markup"]
        self.assertIsInstance(markup, InlineKeyboardMarkup)
        buttons = [button for row in markup.inline_keyboard for button in row]
        self.assertEqual(
            [button.text for button in buttons],
            list(bot.CALLBACK_DATA.values()),
        )
        self.assertEqual(
            [button.callback_data for button in buttons],
            list(bot.CALLBACK_DATA),
        )

    async def test_start_handler_uses_effective_message(self):
        with patch("bot.send_start", new=AsyncMock()) as send_start:
            message = Mock()
            update = Mock()
            update.effective_message = message

            await bot.start(update, Mock())

        send_start.assert_awaited_once_with(message)

    async def test_start_handler_ignores_missing_message(self):
        with patch("bot.send_start", new=AsyncMock()) as send_start:
            update = Mock()
            update.effective_message = None

            await bot.start(update, Mock())

        send_start.assert_not_awaited()


class PlaceholderTests(unittest.IsolatedAsyncioTestCase):
    async def test_show_placeholder_answers_and_replies(self):
        query = Mock()
        query.answer = AsyncMock()
        query.message = Mock()
        query.message.reply_text = AsyncMock()
        update = Mock()
        update.callback_query = query

        await bot.show_placeholder(update, Mock())

        query.answer.assert_awaited_once_with()
        query.message.reply_text.assert_awaited_once_with(bot.PLACEHOLDER_TEXT)

    async def test_show_placeholder_ignores_missing_callback_query(self):
        update = Mock()
        update.callback_query = None

        await bot.show_placeholder(update, Mock())


class ApplicationTests(unittest.TestCase):
    def test_build_application_registers_handlers(self):
        application = bot.build_application("123456:ABC-DEF")
        handlers = [
            handler
            for group in application.handlers.values()
            for handler in group
        ]

        self.assertTrue(
            any(
                isinstance(handler, CommandHandler) and "start" in handler.commands
                for handler in handlers
            )
        )
        self.assertTrue(
            any(isinstance(handler, CallbackQueryHandler) for handler in handlers)
        )

    def test_main_requires_token(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(SystemExit):
                bot.main()


if __name__ == "__main__":
    unittest.main()
