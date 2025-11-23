"""
Main application for Intelligent Travel & Budget Planner

This script demonstrates the usage of the TravelPlannerAgent with examples.
Uses Google Gemini AI for intelligent recommendations.
"""

from travel_planner import TravelPlannerAgent, TravelConstraints
import sys
import os


def get_api_key() -> str:
    """Get Gemini API key from environment or user input"""
    api_key = os.getenv("AIzaSyAo3a4dDvw6YOohVlrLSOBfGwyYqOfmfWM")
    
    if not api_key:
        print("=" * 60)
        print("Gemini API Key Setup")
        print("=" * 60)
        print()
        print("To use AI-powered features, you need a Google Gemini API key.")
        print("Get your free API key from: https://makersuite.google.com/app/apikey")
        print()
        print("You can either:")
        print("  1. Set GEMINI_API_KEY environment variable")
        print("  2. Enter it now (won't be saved)")
        print("  3. Press Enter to continue without AI features")
        print()
        
        user_input = input("Enter Gemini API key (or press Enter to skip): ").strip()
        if user_input:
            api_key = user_input
            # Optionally set it for this session
            os.environ["GEMINI_API_KEY"] = api_key
        else:
            print("Continuing without AI features...")
            print()
    
    return api_key


def main():
    """Main function to run the travel planner"""
    print("=" * 60)
    print("Intelligent Travel & Budget Planner Agent")
    print("Powered by Google Gemini AI")
    print("=" * 60)
    print()
    
    # Get API key (optional - will work in fallback mode without it)
    api_key = None
    if len(sys.argv) > 1 and sys.argv[1] != "--interactive":
        # Only prompt for API key if not in interactive mode (to avoid double prompts)
        api_key = get_api_key()
    
    # Initialize the agent
    agent = TravelPlannerAgent(api_key=api_key)
    
    # Example 1: Basic constrained planning
    print("Example 1: Basic Travel Planning with Budget Constraint")
    print("-" * 60)
    
    constraints = TravelConstraints(
        max_budget=1000.0,
        max_days=5,
        destination="Paris",
        start_date="2024-06-01",
        preferred_activities=["sightseeing", "food"],
        excluded_activities=[]
    )
    
    itinerary, constraint_satisfied = agent.plan_itinerary(constraints)
    
    if not constraint_satisfied:
        print("⚠️  Initial plan exceeds budget. Adjusting...")
        itinerary = agent.adjust_plan_for_constraints(itinerary, constraints)
    
    total_cost = sum(day.total_cost() for day in itinerary)
    print(f"✓ Plan generated for {constraints.destination}")
    print(f"  Total Cost: ${total_cost:.2f} / ${constraints.max_budget:.2f}")
    print(f"  Constraint Satisfied: {'✓ Yes' if total_cost <= constraints.max_budget else '✗ No'}")
    print()
    
    # Export as JSON
    json_output = agent.export_json(itinerary, constraints)
    with open("itinerary.json", "w") as f:
        f.write(json_output)
    print("✓ JSON itinerary saved to 'itinerary.json'")
    
    # Export as Markdown
    markdown_output = agent.export_markdown_table(itinerary, constraints)
    with open("itinerary.md", "w") as f:
        f.write(markdown_output)
    print("✓ Markdown itinerary saved to 'itinerary.md'")
    print()
    
    # Example 2: Scenario Generation
    print("Example 2: Generating Alternative Scenarios")
    print("-" * 60)
    
    scenarios = agent.generate_scenarios(constraints, num_scenarios=3)
    
    for i, (scenario_itinerary, scenario_cost) in enumerate(scenarios, 1):
        print(f"\nScenario {i}:")
        print(f"  Total Cost: ${scenario_cost:.2f}")
        print(f"  Budget Utilization: {scenario_cost / constraints.max_budget * 100:.1f}%")
        print(f"  Activities per day: {sum(len(day.activities) for day in scenario_itinerary) / len(scenario_itinerary):.1f}")
    
    print()
    
    # Example 3: Interactive mode
    if len(sys.argv) > 1 and sys.argv[1] == "--interactive":
        interactive_mode(agent)
    else:
        print("Tip: Run with --interactive flag for interactive mode")
        print()


def interactive_mode(agent: TravelPlannerAgent):
    """Interactive mode for user input"""
    print("=" * 60)
    print("Interactive Travel Planning Mode")
    print("=" * 60)
    print()
    
    # Check if API key is needed
    if not agent.gemini_available:
        api_key = get_api_key()
        if api_key:
            # Reinitialize agent with API key
            agent = TravelPlannerAgent(api_key=api_key)
    
    try:
        destination = input("Enter destination: ").strip()
        max_budget = float(input("Enter maximum budget ($): "))
        max_days = int(input("Enter number of days: "))
        start_date = input("Enter start date (YYYY-MM-DD): ").strip()
        
        print("\nEnter preferred activities (comma-separated, or press Enter to skip):")
        preferred = input().strip()
        preferred_activities = [p.strip() for p in preferred.split(",")] if preferred else []
        
        print("Enter excluded activities (comma-separated, or press Enter to skip):")
        excluded = input().strip()
        excluded_activities = [e.strip() for e in excluded.split(",")] if excluded else []
        
        constraints = TravelConstraints(
            max_budget=max_budget,
            max_days=max_days,
            destination=destination,
            start_date=start_date,
            preferred_activities=preferred_activities,
            excluded_activities=excluded_activities
        )
        
        print("\n" + "=" * 60)
        print("Generating itinerary...")
        print("=" * 60)
        
        itinerary, constraint_satisfied = agent.plan_itinerary(constraints)
        
        if not constraint_satisfied:
            print("⚠️  Adjusting plan to meet budget constraints...")
            itinerary = agent.adjust_plan_for_constraints(itinerary, constraints)
        
        total_cost = sum(day.total_cost() for day in itinerary)
        
        print(f"\n✓ Itinerary Generated!")
        print(f"  Destination: {destination}")
        print(f"  Total Cost: ${total_cost:.2f} / ${max_budget:.2f}")
        print(f"  Budget Remaining: ${max_budget - total_cost:.2f}")
        print()
        
        # Show summary
        print("Day-wise Summary:")
        for day in itinerary:
            print(f"  Day {day.day_number} ({day.date}): ${day.total_cost():.2f} - {len(day.activities)} activities")
        
        print("\nGenerating alternative scenarios...")
        scenarios = agent.generate_scenarios(constraints, num_scenarios=3)
        
        print("\nAlternative Scenarios:")
        for i, (scenario_itinerary, scenario_cost) in enumerate(scenarios, 1):
            print(f"  Scenario {i}: ${scenario_cost:.2f} ({scenario_cost / max_budget * 100:.1f}% of budget)")
        
        # Export options
        print("\nExport options:")
        export_format = input("Export format (json/markdown/both) [default: both]: ").strip().lower()
        
        if export_format in ["json", "both", ""]:
            json_output = agent.export_json(itinerary, constraints)
            filename = f"itinerary_{destination.lower().replace(' ', '_')}.json"
            with open(filename, "w") as f:
                f.write(json_output)
            print(f"✓ JSON saved to '{filename}'")
        
        if export_format in ["markdown", "both", ""]:
            markdown_output = agent.export_markdown_table(itinerary, constraints)
            filename = f"itinerary_{destination.lower().replace(' ', '_')}.md"
            with open(filename, "w") as f:
                f.write(markdown_output)
            print(f"✓ Markdown saved to '{filename}'")
        
    except ValueError as e:
        print(f"Error: Invalid input - {e}")
    except KeyboardInterrupt:
        print("\n\nCancelled by user.")
    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    main()

