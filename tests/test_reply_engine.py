import unittest
from bot.reply_engine import reply_for_message, bot_was_mentioned

class ReplyEngineTests(unittest.TestCase):
    def test_requires_bot_mention(self):
        self.assertIsNone(reply_for_message("@delil nasılsın", "kaplumbik"))

    def test_primary_name(self):
        self.assertEqual(reply_for_message("@kaplumbik aral", "kaplumbik"), "İsyancı")

    def test_alias(self):
        self.assertEqual(reply_for_message("@Kaplumbik ege", "kaplumbik"), "Boş konuşuyor")

    def test_fedya_alias(self):
        self.assertEqual(reply_for_message("@kaplumbik ece", "kaplumbik"), "Bunak")

    def test_bot_mention_token(self):
        self.assertFalse(bot_was_mentioned("kaplumbik merhaba", "kaplumbik"))
        self.assertTrue(bot_was_mentioned("@kaplumbik merhaba", "kaplumbik"))

if __name__ == "__main__":
    unittest.main()
