#!/usr/bin/env python3
"""
Test script for coordinator node
Demonstrates intent recognition and response generation
"""

import sys
sys.path.insert(0, '../src')

from coordinator_node import RobotAssistantCoordinator, Intent

def test_coordinator():
    """Test coordinator with various inputs"""
    print("=" * 60)
    print("Home Robot Assistant - Coordinator Test")
    print("=" * 60)

    coordinator = RobotAssistantCoordinator()

    # Test cases
    test_cases = [
        ("What's the weather?", Intent.CHECK_WEATHER),
        ("Bring me the charger", Intent.FETCH_OBJECT),
        ("When's the next train to downtown?", Intent.GET_TRANSIT),
        ("Plan a trip to the park", Intent.PLAN_TRIP),
        ("Save a note: Remember to buy groceries", Intent.SAVE_NOTE),
        ("Show my notes", Intent.GET_NOTES),
        ("Remind me to drink water in 30 minutes", Intent.SET_REMINDER),
        ("Show my reminders", Intent.GET_REMINDERS),
        ("Help", Intent.HELP),
        ("Hello", Intent.UNKNOWN),
        ("Get the water bottle", Intent.FETCH_OBJECT),
        ("Is it raining?", Intent.CHECK_WEATHER),
        ("Plan a trip to the airport", Intent.PLAN_TRIP),
        ("Set a reminder to call mom", Intent.SET_REMINDER),
    ]

    passed = 0
    failed = 0

    for user_input, expected_intent in test_cases:
        intent, data = coordinator.parse_intent(user_input)

        status = "✓ PASS" if intent == expected_intent else "✗ FAIL"
        if intent == expected_intent:
            passed += 1
        else:
            failed += 1

        print(f"\n{status}")
        print(f"  Input:    {user_input}")
        print(f"  Expected: {expected_intent.value}")
        print(f"  Got:      {intent.value}")
        if data:
            print(f"  Data:     {data}")

    # Process some inputs and show responses
    print("\n" + "=" * 60)
    print("Response Generation Examples")
    print("=" * 60)

    response_examples = [
        "Bring me the charger",
        "What's the weather?",
        "Plan a trip to the park",
        "Remind me to drink water in 30 minutes",
    ]

    for user_input in response_examples:
        response = coordinator.process_input(user_input)
        print(f"\nUser:   {user_input}")
        print(f"Robot:  {response}")

    # Print test summary
    print("\n" + "=" * 60)
    print(f"Test Results: {passed} passed, {failed} failed")
    print(f"Success Rate: {passed / (passed + failed) * 100:.1f}%")
    print("=" * 60)

def test_intent_extraction():
    """Test specific data extraction functions"""
    print("\n" + "=" * 60)
    print("Intent Data Extraction Tests")
    print("=" * 60)

    coordinator = RobotAssistantCoordinator()

    # Test object name extraction
    print("\nObject Extraction:")
    object_tests = [
        "Bring me the charger",
        "Get the water bottle",
        "Fetch my phone",
    ]
    for text in object_tests:
        obj = coordinator._extract_object_name(text)
        print(f"  '{text}' -> '{obj}'")

    # Test destination extraction
    print("\nDestination Extraction:")
    dest_tests = [
        "Plan a trip to the park",
        "Route to the airport",
        "How to get to downtown",
    ]
    for text in dest_tests:
        dest = coordinator._extract_destination(text)
        print(f"  '{text}' -> '{dest}'")

    # Test reminder time extraction
    print("\nReminder Time Extraction:")
    reminder_tests = [
        "Remind me to drink water in 30 minutes",
        "Set reminder in 2 hours to take medicine",
        "Remind me in 1 day about the meeting",
    ]
    for text in reminder_tests:
        intent, data = coordinator.parse_intent(text)
        print(f"  '{text}'")
        if data:
            print(f"    -> Time: {data.get('time')}, Content: {data.get('content')}")

def test_conversation_history():
    """Test conversation history tracking"""
    print("\n" + "=" * 60)
    print("Conversation History Test")
    print("=" * 60)

    coordinator = RobotAssistantCoordinator()

    inputs = [
        "What's the weather?",
        "Bring me the charger",
        "Set a reminder in 30 minutes",
    ]

    for user_input in inputs:
        coordinator.process_input(user_input)

    history = coordinator.get_conversation_history()
    print(f"\nConversation history ({len(history)} messages):")
    for msg in history:
        if msg.get('role') == 'user':
            print(f"  User:   {msg['input']}")
        else:
            print(f"  Robot:  {msg['response']}")

def main():
    """Run all tests"""
    try:
        test_coordinator()
        test_intent_extraction()
        test_conversation_history()
        print("\n✓ All tests completed!")
    except Exception as e:
        print(f"\n✗ Test failed with error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()
