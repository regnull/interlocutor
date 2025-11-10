"""
Simple example demonstrating the Interlocutor framework.

This example creates a basic customer onboarding conversation with multiple stages.
"""

from interlocutor import (
    Session,
    CollectDataStage,
    ConfirmationStage,
    SelectionStage,
    PresentationStage,
    ComputationStage,
)


def calculate_discount(context):
    """Calculate discount based on subscription tier."""
    tier = context.get("tier", "basic")
    discounts = {
        "basic": 0,
        "pro": 10,
        "enterprise": 25,
    }
    return discounts.get(tier, 0)


def create_onboarding_session():
    """Create a customer onboarding session with multiple stages."""

    session = Session(
        session_id="onboarding_001",
        description="Customer onboarding workflow",
        initial_context={"company": "Acme Corp"}
    )

    # Stage 1: Collect name
    session.add_stage(
        CollectDataStage(
            stage_id="name",
            description="Collect customer name",
            prompt_template="Welcome to {company}! What is your name?",
            validation_fn=lambda x: len(x.strip()) > 0,
        )
    )

    # Stage 2: Collect email
    session.add_stage(
        CollectDataStage(
            stage_id="email",
            description="Collect customer email",
            prompt_template="Thank you! What is your email address?",
            validation_fn=lambda x: "@" in x and "." in x,
        )
    )

    # Stage 3: Select subscription tier
    session.add_stage(
        SelectionStage(
            stage_id="tier",
            description="Select subscription tier",
            prompt_template="Please select your subscription tier:",
            options=["basic", "pro", "enterprise"],
        )
    )

    # Stage 4: Compute discount (no user interaction)
    session.add_stage(
        ComputationStage(
            stage_id="discount",
            description="Calculate discount",
            computation_fn=calculate_discount,
        )
    )

    # Stage 5: Confirm information
    session.add_stage(
        ConfirmationStage(
            stage_id="confirm",
            description="Confirm subscription details",
            prompt_template=(
                "Please confirm your information:\n"
                "Name: {name}\n"
                "Email: {email}\n"
                "Tier: {tier}\n"
                "Discount: {discount}%\n\n"
                "Is this correct? (yes/no)"
            ),
            next_stage_resolver=lambda ctx: "complete" if ctx.get("confirm") else "name"
        )
    )

    # Stage 6: Presentation - success message
    session.add_stage(
        PresentationStage(
            stage_id="complete",
            description="Show completion message",
            presentation_template=(
                "Thank you, {name}! Your {tier} subscription has been created.\n"
                "You're receiving a {discount}% discount!\n"
                "A confirmation email has been sent to {email}."
            ),
        )
    )

    return session


def main():
    """Run the example conversation."""
    session = create_onboarding_session()

    # Start the session
    print("=" * 50)
    print("STARTING CUSTOMER ONBOARDING")
    print("=" * 50)
    print()

    prompt = session.start()
    print(f"Bot: {prompt}")
    print()

    # Simulate user interactions
    test_inputs = [
        "John Doe",           # name
        "john@example.com",   # email
        "pro",                # tier selection
        "yes",                # confirmation
    ]

    for user_input in test_inputs:
        print(f"User: {user_input}")
        response = session.process_input(user_input)

        if response["success"]:
            print(f"Bot: {response['message']}")
            if response["session_complete"]:
                print("\n" + "=" * 50)
                print("SESSION COMPLETED")
                print("=" * 50)
                break
        else:
            print(f"Error: {response['message']}")

        print()

    # Print session summary
    print("\nSession Summary:")
    print("-" * 50)
    summary = session.get_summary()
    for key, value in summary.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
