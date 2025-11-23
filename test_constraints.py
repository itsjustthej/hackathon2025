"""
Test script to demonstrate constraint satisfaction and scenario generation
"""

from travel_planner import TravelPlannerAgent, TravelConstraints


def test_constraint_satisfaction():
    """Test that the agent properly handles budget constraints"""
    print("=" * 60)
    print("Testing Constraint Satisfaction")
    print("=" * 60)
    print()
    
    agent = TravelPlannerAgent()
    
    # Test with a very tight budget
    print("Test 1: Tight Budget Constraint ($300 for 5 days)")
    print("-" * 60)
    constraints = TravelConstraints(
        max_budget=300.0,
        max_days=5,
        destination="Tokyo",
        start_date="2024-07-01"
    )
    
    itinerary, constraint_satisfied = agent.plan_itinerary(constraints)
    total_cost = sum(day.total_cost() for day in itinerary)
    
    print(f"Initial Plan Cost: ${total_cost:.2f}")
    print(f"Budget Limit: ${constraints.max_budget:.2f}")
    print(f"Constraint Satisfied: {constraint_satisfied}")
    
    if not constraint_satisfied:
        print("\nAdjusting plan to meet constraints...")
        adjusted_itinerary = agent.adjust_plan_for_constraints(itinerary, constraints)
        adjusted_cost = sum(day.total_cost() for day in adjusted_itinerary)
        print(f"Adjusted Plan Cost: ${adjusted_cost:.2f}")
        print(f"Constraint Satisfied After Adjustment: {adjusted_cost <= constraints.max_budget}")
        itinerary = adjusted_itinerary
    
    print(f"\nFinal Cost: ${sum(day.total_cost() for day in itinerary):.2f}")
    print(f"Budget Remaining: ${constraints.max_budget - sum(day.total_cost() for day in itinerary):.2f}")
    print()
    
    # Test scenario generation
    print("Test 2: Scenario Generation")
    print("-" * 60)
    constraints2 = TravelConstraints(
        max_budget=1000.0,
        max_days=5,
        destination="Barcelona",
        start_date="2024-08-01"
    )
    
    scenarios = agent.generate_scenarios(constraints2, num_scenarios=3)
    
    print(f"Generated {len(scenarios)} alternative scenarios:")
    for i, (scenario_itinerary, scenario_cost) in enumerate(scenarios, 1):
        print(f"\n  Scenario {i}:")
        print(f"    Total Cost: ${scenario_cost:.2f}")
        print(f"    Budget Utilization: {scenario_cost / constraints2.max_budget * 100:.1f}%")
        print(f"    Average Daily Cost: ${scenario_cost / len(scenario_itinerary):.2f}")
        print(f"    Total Activities: {sum(len(day.activities) for day in scenario_itinerary)}")
    
    print()
    print("=" * 60)
    print("All tests completed!")
    print("=" * 60)


if __name__ == "__main__":
    test_constraint_satisfaction()

