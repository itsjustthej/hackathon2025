"""
Test script to verify Gemini integration
"""

from travel_planner import TravelPlannerAgent, TravelConstraints
import os

def test_gemini_integration():
    """Test Gemini integration"""
    print("=" * 60)
    print("Testing Gemini Integration")
    print("=" * 60)
    print()
    
    # Check if API key is available
    api_key = os.getenv("GEMINI_API_KEY")
    if api_key:
        print(f"✓ API key found (length: {len(api_key)})")
    else:
        print("⚠ API key not found - will test in fallback mode")
    
    print()
    
    # Initialize agent
    agent = TravelPlannerAgent(api_key=api_key)
    
    print(f"Gemini Available: {agent.gemini_available}")
    print()
    
    # Test with a simple constraint
    constraints = TravelConstraints(
        max_budget=500.0,
        max_days=3,
        destination="Tokyo",
        start_date="2024-07-01",
        preferred_activities=["sightseeing", "food"]
    )
    
    print("Generating itinerary...")
    itinerary, constraint_satisfied = agent.plan_itinerary(constraints)
    
    total_cost = sum(day.total_cost() for day in itinerary)
    print(f"\n✓ Itinerary generated!")
    print(f"  Total Cost: ${total_cost:.2f}")
    print(f"  Constraint Satisfied: {constraint_satisfied}")
    print(f"  Days: {len(itinerary)}")
    print(f"  Total Activities: {sum(len(day.activities) for day in itinerary)}")
    
    if agent.gemini_available:
        print("\n🤖 Getting AI insights...")
        insights = agent._get_gemini_insights(itinerary, constraints)
        if insights:
            print("\nAI Insights:")
            print(insights)
    
    print("\n" + "=" * 60)
    print("Test completed!")
    print("=" * 60)

if __name__ == "__main__":
    test_gemini_integration()

