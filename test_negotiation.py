import argparse
import logging
import time

from ovo_hack_48.matching.data_loader import MatchingData

from ovo_hack_48.negotiation.engine import (
    start_conversation,
    generate_creator_response,
    process_brand_message,
)

from ovo_hack_48.negotiation.models import (
    ConversationStatus,
    MAX_COUNTEROFFERS,
)

from ovo_hack_48.negotiation.persistence import (
    save_conversation,
    load_conversation,
    list_conversations,
)


logging.basicConfig(
    level=logging.WARNING,
    format="%(asctime)s | %(name)s | %(levelname)s | %(message)s",
)

logging.getLogger("ovo_hack_48.llm").setLevel(logging.INFO)
logging.getLogger("ovo_hack_48.negotiation").setLevel(logging.INFO)


def display_history(conversation):

    for message in conversation.messages:
        print(f"\n{message.role.upper()}")
        print(message.message)


def display_status(conversation):

    print("\nConversation ID:", conversation.conversation_id)
    print("Status:", conversation.status.value)
    print("Messages:", len(conversation.messages))

    print(
        "Counteroffers:",
        f"{conversation.counteroffer_count}/{MAX_COUNTEROFFERS}",
    )

    print("Agreed rate:", conversation.agreed_rate)

    if conversation.pending_terms:
        print("Pending review:", conversation.pending_terms)


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument("--resume", type=str)
    parser.add_argument("--list", action="store_true")

    args = parser.parse_args()

    if args.list:

        ids = list_conversations()

        if not ids:
            print("No saved conversations.")
            return

        print("\nSAVED CONVERSATIONS")

        for conversation_id in ids:

            conversation = load_conversation(conversation_id)

            print(
                f"{conversation_id} | "
                f"{conversation.campaign_id} | "
                f"{conversation.creator_id} | "
                f"{conversation.status.value} | "
                f"{len(conversation.messages)} messages"
            )

        return

    data = MatchingData()

    if args.resume:

        conversation = load_conversation(args.resume)

        print("\nCONVERSATION RESTORED")

    else:

        conversation = start_conversation(
            data,
            "CMP028",
            "ACC108",
        )

        save_conversation(conversation)

    campaign = data.campaigns[conversation.campaign_id]
    brand = data.brands[campaign.brand_id]
    creator = data.creators[conversation.creator_id]

    print("\n" + "=" * 60)
    print("OVO — LIVE NEGOTIATION")
    print("=" * 60)

    print("Conversation ID:", conversation.conversation_id)
    print("You represent:", brand.name)
    print("AI represents:", creator.name)
    print("Campaign:", campaign.campaign_name)
    print("Deliverable:", campaign.deliverable)
    print("Initial budget:", campaign.budget_per_creator)

    print("\nCommands: /exit | /history | /status")

    display_history(conversation)

    if conversation.is_terminal:

        print("\nThis conversation has already ended.")
        display_status(conversation)
        return

    # Generate a response only when the creator owes a reply.

    if (
        conversation.status != ConversationStatus.STALLED
        and conversation.messages
        and conversation.messages[-1].role == "brand"
    ):

        print("\nCreator is responding...", flush=True)

        start = time.perf_counter()

        updated = generate_creator_response(
            data,
            conversation,
        )

        save_conversation(updated)
        conversation = updated

        print(f"\n{creator.name.upper()}")
        print(conversation.messages[-1].message)

        print(
            f"\nResponse time: "
            f"{time.perf_counter() - start:.2f}s"
        )

    while not conversation.is_terminal:

        print("\n" + "-" * 60)

        print("Status:", conversation.status.value)

        print(
            "Counteroffers:",
            f"{conversation.counteroffer_count}/{MAX_COUNTEROFFERS}",
        )

        if conversation.pending_terms:
            print("Pending review:", conversation.pending_terms)

        message = input("\nYOU (BRAND): ").strip()

        if not message:
            continue

        if message == "/exit":

            print("\nConversation saved.")
            print("Resume using:")
            print(
                "uv run python test_negotiation.py "
                f"--resume {conversation.conversation_id}"
            )

            break

        if message == "/history":
            display_history(conversation)
            continue

        if message == "/status":
            display_status(conversation)
            continue

        print("\nProcessing...", flush=True)

        start = time.perf_counter()

        try:

            updated = process_brand_message(
                data,
                conversation,
                message,
            )

            save_conversation(updated)

            conversation = updated

        except Exception as error:

            print("\nNegotiation error:", error)
            print("Previous saved state preserved.")
            continue

        elapsed = time.perf_counter() - start

        if conversation.status == ConversationStatus.WITHDRAWN:

            print("\nBrand withdrew from the campaign.")
            break

        if conversation.status == ConversationStatus.STALLED:

            print("\nNegotiation paused and saved.")
            print("You can resume this conversation later.")

            continue

        latest = conversation.messages[-1]

        print(f"\n{creator.name.upper()}")
        print(latest.message)

        print(f"\nResponse time: {elapsed:.2f}s")

    print("\n" + "=" * 60)
    print("NEGOTIATION SUMMARY")
    print("=" * 60)

    display_status(conversation)

    print(
        "\nSaved to:",
        f"data/conversations/{conversation.conversation_id}.json",
    )


if __name__ == "__main__":
    main()