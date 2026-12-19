import logging

from ovo_hack_48.reply_interpreter import interpret_reply


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

creator_message = "I love the campaign, but I would need 4,000 USD."

result = interpret_reply(creator_message)

print("\nValidated output:")
print(result.model_dump_json(indent=2))