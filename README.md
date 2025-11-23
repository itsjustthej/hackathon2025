# Intelligent Travel & Budget Planner Agent

An intelligent agent system that handles constrained planning for travel itineraries with budget constraints, generates structured outputs, and creates alternative scenarios.

## Features

### 1. Constraint Satisfaction
- Validates budget constraints (e.g., budget ≤ $1000)
- Automatically adjusts plans when constraints are violated
- Ensures all generated plans respect the specified budget limits

### 2. AI-Powered Recommendations (Gemini)
- **Destination-Specific Activities**: Uses Google Gemini AI to generate realistic, destination-specific activity recommendations
- **Intelligent Insights**: AI-generated analysis of your itinerary with optimization suggestions
- **Context-Aware Planning**: Considers destination, budget tier, and preferences for better recommendations

### 3. Structured Itinerary Output
- **JSON Format**: Machine-readable structured data with full itinerary details
- **Markdown Table Format**: Human-readable day-wise itinerary with tables and summaries
- Includes cost breakdowns, activity types, durations, and locations
- AI insights included in Markdown export when available

### 4. Scenario Generation
- Generates multiple alternative plans with different budget levels
- Creates lower-cost versions automatically
- Compares scenarios side-by-side for decision making

## Installation

**Requirements:**
- Python 3.7 or higher
- Google Gemini API key (optional, for AI features)

### Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. (Optional) Set up Gemini API key for AI features:
   - Get a free API key from [Google AI Studio](https://makersuite.google.com/app/apikey)
   - Set it as an environment variable:
     ```bash
     # Windows
     set GEMINI_API_KEY=your_api_key_here
     
     # Linux/Mac
     export GEMINI_API_KEY=your_api_key_here
     ```
   - Or the application will prompt you to enter it when you run it

**Note:** The application works in fallback mode without the API key, but AI-powered features (destination-specific recommendations, insights) will be disabled.

## Usage

### Basic Usage

Run the main script to see example itineraries:

```bash
python main.py
```

This will:
1. Generate a sample travel plan for Paris with a $1000 budget
2. Export the itinerary as both JSON and Markdown
3. Generate alternative scenarios

### Interactive Mode

For custom travel planning:

```bash
python main.py --interactive
```

The interactive mode will prompt you for:
- Destination
- Maximum budget
- Number of days
- Start date
- Preferred activities (optional)
- Excluded activities (optional)

### Programmatic Usage

```python
from travel_planner import TravelPlannerAgent, TravelConstraints

# Initialize the agent
agent = TravelPlannerAgent()

# Define constraints
constraints = TravelConstraints(
    max_budget=1000.0,
    max_days=5,
    destination="Tokyo",
    start_date="2024-07-01",
    preferred_activities=["sightseeing", "food"],
    excluded_activities=["shopping"]
)

# Generate itinerary
itinerary, constraint_satisfied = agent.plan_itinerary(constraints)

# Adjust if needed
if not constraint_satisfied:
    itinerary = agent.adjust_plan_for_constraints(itinerary, constraints)

# Export as JSON
json_output = agent.export_json(itinerary, constraints)
print(json_output)

# Export as Markdown
markdown_output = agent.export_markdown_table(itinerary, constraints)
print(markdown_output)

# Generate alternative scenarios
scenarios = agent.generate_scenarios(constraints, num_scenarios=3)
for i, (scenario_itinerary, cost) in enumerate(scenarios, 1):
    print(f"Scenario {i}: ${cost:.2f}")
```

## Output Formats

### JSON Output

The JSON output includes:
- Complete constraint information
- Day-wise itinerary with all activities
- Summary statistics (total cost, average daily cost, budget utilization)

Example structure:
```json
{
  "constraints": {
    "max_budget": 1000.0,
    "max_days": 5,
    "destination": "Paris",
    ...
  },
  "itinerary": [
    {
      "day_number": 1,
      "date": "2024-06-01",
      "activities": [...],
      "total_cost": 150.0,
      "total_duration_hours": 8.0
    },
    ...
  ],
  "summary": {
    "total_cost": 750.0,
    "total_days": 5,
    "average_daily_cost": 150.0,
    "budget_utilization": 75.0
  }
}
```

### Markdown Output

The Markdown output includes:
- Summary table with key metrics
- Day-wise itinerary tables
- Activity details (name, type, cost, duration, location)
- Daily totals and summaries

## Architecture

### Core Components

1. **TravelPlannerAgent**: Main agent class that handles planning logic
2. **TravelConstraints**: Data class for constraint specification
3. **DayPlan**: Represents a single day's activities
4. **Activity**: Represents individual activities with cost, duration, and location

### Constraint Satisfaction Logic

The agent uses a multi-step approach:

1. **Initial Planning**: Generates a plan based on budget per day
2. **Constraint Validation**: Checks if total cost exceeds budget
3. **Automatic Adjustment**: If constraints are violated:
   - Replaces expensive activities with cheaper alternatives
   - Removes non-essential activities
   - Prioritizes accommodation and essential activities
4. **Verification**: Ensures final plan satisfies all constraints

### Scenario Generation

The agent generates alternative scenarios by:
- Creating plans with progressively lower budgets (80%, 60%, 40% of original)
- Adjusting each scenario to meet its budget constraint
- Sorting scenarios by cost for easy comparison

## Activity Database

The agent includes a sample activity database with three tiers:
- **Budget**: Low-cost options (hostels, public transport, street food)
- **Mid-range**: Moderate options (3-star hotels, restaurants, guided tours)
- **Luxury**: High-end options (5-star hotels, private tours, fine dining)

In production, this would be replaced with real-time data from travel APIs.

## Example Output

### Console Output
```
Example 1: Basic Travel Planning with Budget Constraint
------------------------------------------------------------
✓ Plan generated for Paris
  Total Cost: $750.00 / $1000.00
  Constraint Satisfied: ✓ Yes

✓ JSON itinerary saved to 'itinerary.json'
✓ Markdown itinerary saved to 'itinerary.md'

Example 2: Generating Alternative Scenarios
------------------------------------------------------------

Scenario 1:
  Total Cost: $400.00
  Budget Utilization: 40.0%
  Activities per day: 3.0

Scenario 2:
  Total Cost: $600.00
  Budget Utilization: 60.0%
  Activities per day: 3.5

Scenario 3:
  Total Cost: $750.00
  Budget Utilization: 75.0%
  Activities per day: 4.0
```

## Future Enhancements

Potential improvements:
- Integration with real travel APIs (booking.com, expedia, etc.)
- Machine learning for personalized recommendations
- Multi-destination planning
- Weather and season considerations
- User preference learning
- Real-time price updates
- Currency conversion
- Group travel planning

## License

This project is provided as-is for educational and demonstration purposes.

## Author

Intelligent Travel & Budget Planner Agent
Created for constrained planning and structured output generation demonstration.

