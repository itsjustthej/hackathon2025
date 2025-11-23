"""
Intelligent Travel & Budget Planner Agent

This module provides an agent that handles constrained planning for travel itineraries
with budget constraints, structured output generation, and scenario generation.
Uses Google Gemini AI for intelligent recommendations and destination-specific insights.
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
import json
import os
from enum import Enum

try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False
    print("Warning: google-generativeai not installed. Install with: pip install google-generativeai")


class ActivityType(Enum):
    """Types of travel activities"""
    ACCOMMODATION = "accommodation"
    TRANSPORTATION = "transportation"
    FOOD = "food"
    ACTIVITY = "activity"
    SIGHTSEEING = "sightseeing"
    SHOPPING = "shopping"


@dataclass
class Activity:
    """Represents a single activity in the itinerary"""
    name: str
    type: ActivityType
    cost: float
    duration_hours: float
    location: str
    description: str = ""
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON serialization"""
        return {
            "name": self.name,
            "type": self.type.value,
            "cost": self.cost,
            "duration_hours": self.duration_hours,
            "location": self.location,
            "description": self.description
        }


@dataclass
class DayPlan:
    """Represents a single day's plan"""
    day_number: int
    date: str
    activities: List[Activity]
    
    def total_cost(self) -> float:
        """Calculate total cost for the day"""
        return sum(activity.cost for activity in self.activities)
    
    def total_duration(self) -> float:
        """Calculate total duration for the day"""
        return sum(activity.duration_hours for activity in self.activities)
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON serialization"""
        return {
            "day_number": self.day_number,
            "date": self.date,
            "activities": [activity.to_dict() for activity in self.activities],
            "total_cost": self.total_cost(),
            "total_duration_hours": self.total_duration()
        }


@dataclass
class TravelConstraints:
    """Represents constraints for travel planning"""
    max_budget: float
    max_days: int
    destination: str
    start_date: str
    preferred_activities: List[str] = None
    excluded_activities: List[str] = None
    
    def __post_init__(self):
        if self.preferred_activities is None:
            self.preferred_activities = []
        if self.excluded_activities is None:
            self.excluded_activities = []
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return asdict(self)


class TravelPlannerAgent:
    """
    Intelligent Travel & Budget Planner Agent
    
    Handles constrained planning, generates structured outputs,
    and creates alternative scenarios.
    Uses Google Gemini AI for intelligent recommendations.
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the travel planner agent
        
        Args:
            api_key: Google Gemini API key. If not provided, will try to get from
                    GEMINI_API_KEY environment variable. If not available, will
                    work in fallback mode without AI features.
        """
        # Initialize Gemini
        self.gemini_available = False
        self.model = None
        
        if GEMINI_AVAILABLE:
            api_key = api_key or os.getenv("GEMINI_API_KEY")
            if api_key:
                try:
                    genai.configure(api_key=api_key)
                    self.model = genai.GenerativeModel('gemini-pro')
                    self.gemini_available = True
                    print("✓ Gemini AI initialized successfully")
                except Exception as e:
                    print(f"Warning: Could not initialize Gemini: {e}")
                    print("Continuing in fallback mode without AI features")
            else:
                print("Warning: GEMINI_API_KEY not found. Set it as environment variable or pass as parameter.")
                print("Continuing in fallback mode without AI features")
        else:
            print("Warning: Gemini SDK not available. Install with: pip install google-generativeai")
            print("Continuing in fallback mode without AI features")
        
        # Sample activity database (in production, this would be from an API or database)
        self.activity_database = self._initialize_activity_database()
    
    def _initialize_activity_database(self) -> Dict[str, List[Activity]]:
        """Initialize a sample activity database"""
        # This is a simplified database. In production, this would come from external APIs
        return {
            "budget": [
                Activity("Hostel Stay", ActivityType.ACCOMMODATION, 30, 0, "City Center", "Budget-friendly hostel"),
                Activity("Public Transport Day Pass", ActivityType.TRANSPORTATION, 10, 0, "City", "Unlimited public transport"),
                Activity("Street Food", ActivityType.FOOD, 15, 1, "Local Market", "Local street food experience"),
                Activity("Free Walking Tour", ActivityType.SIGHTSEEING, 0, 3, "Historic District", "Guided walking tour"),
                Activity("Public Park Visit", ActivityType.ACTIVITY, 0, 2, "City Park", "Relaxing in public park"),
            ],
            "mid_range": [
                Activity("3-Star Hotel", ActivityType.ACCOMMODATION, 80, 0, "City Center", "Comfortable 3-star hotel"),
                Activity("Taxi/Uber", ActivityType.TRANSPORTATION, 25, 0, "City", "Convenient transportation"),
                Activity("Restaurant Meal", ActivityType.FOOD, 40, 1.5, "Restaurant District", "Nice restaurant meal"),
                Activity("Museum Entry", ActivityType.SIGHTSEEING, 20, 2, "Museum District", "Entry to major museum"),
                Activity("Guided Tour", ActivityType.ACTIVITY, 50, 4, "Tourist Area", "Professional guided tour"),
            ],
            "luxury": [
                Activity("5-Star Hotel", ActivityType.ACCOMMODATION, 200, 0, "City Center", "Luxury 5-star hotel"),
                Activity("Private Car", ActivityType.TRANSPORTATION, 60, 0, "City", "Private car service"),
                Activity("Fine Dining", ActivityType.FOOD, 100, 2, "Upscale District", "Fine dining experience"),
                Activity("VIP Museum Tour", ActivityType.SIGHTSEEING, 80, 3, "Museum District", "VIP museum experience"),
                Activity("Private Tour", ActivityType.ACTIVITY, 150, 5, "Tourist Area", "Private guided tour"),
            ]
        }
    
    def _get_gemini_recommendations(self, destination: str, budget_tier: str, preferred_activities: List[str]) -> List[Activity]:
        """
        Use Gemini to get destination-specific activity recommendations
        
        Returns:
            List of Activity objects recommended by Gemini
        """
        if not self.gemini_available or not self.model:
            return []
        
        try:
            prompt = f"""You are a travel planning expert. Suggest 5-7 specific activities for a trip to {destination}.

Budget tier: {budget_tier}
Preferred activities: {', '.join(preferred_activities) if preferred_activities else 'None specified'}

For each activity, provide:
1. Activity name (specific and realistic)
2. Type (one of: accommodation, transportation, food, activity, sightseeing, shopping)
3. Estimated cost in USD (realistic for {budget_tier} tier)
4. Duration in hours
5. Location/area name
6. Brief description (1 sentence)

Format as JSON array with keys: name, type, cost, duration_hours, location, description.

Example format:
[
  {{"name": "Eiffel Tower Visit", "type": "sightseeing", "cost": 25, "duration_hours": 2, "location": "Champ de Mars", "description": "Iconic landmark visit with elevator access"}},
  {{"name": "Local Bistro Dinner", "type": "food", "cost": 45, "duration_hours": 1.5, "location": "Montmartre", "description": "Traditional French cuisine in charming neighborhood"}}
]

Return ONLY valid JSON, no additional text."""

            response = self.model.generate_content(prompt)
            response_text = response.text.strip()
            
            # Clean up response (remove markdown code blocks if present)
            if response_text.startswith("```json"):
                response_text = response_text[7:]
            if response_text.startswith("```"):
                response_text = response_text[3:]
            if response_text.endswith("```"):
                response_text = response_text[:-3]
            response_text = response_text.strip()
            
            activities_data = json.loads(response_text)
            
            activities = []
            for act_data in activities_data:
                try:
                    activity_type = ActivityType[act_data["type"].upper().replace("-", "_")]
                    activity = Activity(
                        name=act_data["name"],
                        type=activity_type,
                        cost=float(act_data["cost"]),
                        duration_hours=float(act_data["duration_hours"]),
                        location=act_data["location"],
                        description=act_data.get("description", "")
                    )
                    activities.append(activity)
                except (KeyError, ValueError) as e:
                    # Skip invalid activities
                    continue
            
            return activities
            
        except Exception as e:
            print(f"Warning: Could not get Gemini recommendations: {e}")
            return []
    
    def _get_gemini_insights(self, itinerary: List[DayPlan], constraints: TravelConstraints) -> str:
        """
        Get AI-generated insights about the itinerary
        
        Returns:
            String with insights and recommendations
        """
        if not self.gemini_available or not self.model:
            return ""
        
        try:
            itinerary_summary = []
            for day in itinerary:
                day_activities = ", ".join([f"{a.name} (${a.cost})" for a in day.activities])
                itinerary_summary.append(f"Day {day.day_number}: {day_activities}")
            
            prompt = f"""Analyze this travel itinerary and provide brief insights (2-3 sentences):

Destination: {constraints.destination}
Budget: ${constraints.max_budget} for {constraints.max_days} days
Total Cost: ${sum(day.total_cost() for day in itinerary):.2f}

Itinerary:
{chr(10).join(itinerary_summary)}

Provide:
1. Overall assessment of the plan
2. Any budget optimization suggestions
3. Missing activity types that might enhance the experience

Keep response concise (2-3 sentences max)."""

            response = self.model.generate_content(prompt)
            return response.text.strip()
            
        except Exception as e:
            print(f"Warning: Could not get Gemini insights: {e}")
            return ""
    
    def plan_itinerary(self, constraints: TravelConstraints) -> Tuple[List[DayPlan], bool]:
        """
        Plan an itinerary based on constraints.
        Uses Gemini AI for destination-specific recommendations when available.
        
        Returns:
            Tuple of (itinerary, constraint_satisfied)
        """
        itinerary = []
        total_cost = 0.0
        start_date = datetime.strptime(constraints.start_date, "%Y-%m-%d")
        
        # Determine activity tier based on budget per day
        budget_per_day = constraints.max_budget / constraints.max_days
        if budget_per_day < 50:
            tier = "budget"
        elif budget_per_day < 150:
            tier = "mid_range"
        else:
            tier = "luxury"
        
        # Get Gemini recommendations if available
        gemini_activities = []
        if self.gemini_available:
            print(f"🤖 Getting AI recommendations for {constraints.destination}...")
            gemini_activities = self._get_gemini_recommendations(
                constraints.destination,
                tier,
                constraints.preferred_activities
            )
            if gemini_activities:
                print(f"✓ Received {len(gemini_activities)} AI-recommended activities")
        
        for day_num in range(1, constraints.max_days + 1):
            current_date = start_date + timedelta(days=day_num - 1)
            day_activities = []
            day_cost = 0.0
            
            # Select activities for the day - prefer Gemini recommendations if available
            if gemini_activities:
                available_activities = gemini_activities.copy()
            else:
                available_activities = self.activity_database[tier].copy()
            
            # Filter based on preferences
            if constraints.preferred_activities:
                filtered = [
                    a for a in available_activities 
                    if any(pref.lower() in a.name.lower() or pref.lower() in a.type.value.lower() 
                          for pref in constraints.preferred_activities)
                ]
                if filtered:
                    available_activities = filtered
            
            # Filter excluded activities
            if constraints.excluded_activities:
                available_activities = [
                    a for a in available_activities
                    if not any(excl.lower() in a.name.lower() or excl.lower() in a.type.value.lower()
                              for excl in constraints.excluded_activities)
                ]
            
            # Build day plan
            remaining_budget = (constraints.max_budget - total_cost) / (constraints.max_days - day_num + 1)
            
            # Add accommodation (once per day)
            accommodation = next(
                (a for a in available_activities if a.type == ActivityType.ACCOMMODATION),
                None
            )
            if not accommodation and not gemini_activities:
                # Fallback to database
                accommodation = next(
                    (a for a in self.activity_database[tier] if a.type == ActivityType.ACCOMMODATION),
                    None
                )
            
            if accommodation and (total_cost + accommodation.cost) <= constraints.max_budget:
                day_activities.append(accommodation)
                day_cost += accommodation.cost
            
            # Add other activities
            other_activities = [a for a in available_activities if a.type != ActivityType.ACCOMMODATION]
            if not other_activities and not gemini_activities:
                other_activities = [a for a in self.activity_database[tier] if a.type != ActivityType.ACCOMMODATION]
            
            for activity in other_activities[:3]:  # Limit to 3 additional activities per day
                if (total_cost + day_cost + activity.cost) <= constraints.max_budget:
                    day_activities.append(activity)
                    day_cost += activity.cost
                else:
                    break
            
            day_plan = DayPlan(
                day_number=day_num,
                date=current_date.strftime("%Y-%m-%d"),
                activities=day_activities
            )
            
            itinerary.append(day_plan)
            total_cost += day_cost
        
        # Check constraint satisfaction
        constraint_satisfied = total_cost <= constraints.max_budget
        
        return itinerary, constraint_satisfied
    
    def adjust_plan_for_constraints(self, itinerary: List[DayPlan], constraints: TravelConstraints) -> List[DayPlan]:
        """
        Adjust the plan to satisfy constraints by reducing costs.
        """
        total_cost = sum(day.total_cost() for day in itinerary)
        
        if total_cost <= constraints.max_budget:
            return itinerary
        
        # Need to reduce costs
        adjusted_itinerary = []
        remaining_budget = constraints.max_budget
        
        for day_plan in itinerary:
            adjusted_activities = []
            day_budget = remaining_budget / (len(itinerary) - len(adjusted_itinerary))
            
            for activity in day_plan.activities:
                # For accommodation, try to find cheaper alternative
                if activity.type == ActivityType.ACCOMMODATION:
                    cheaper = self._find_cheaper_alternative(activity, day_budget)
                    if cheaper:
                        adjusted_activities.append(cheaper)
                        day_budget -= cheaper.cost
                    elif activity.cost <= day_budget:
                        adjusted_activities.append(activity)
                        day_budget -= activity.cost
                else:
                    if activity.cost <= day_budget:
                        adjusted_activities.append(activity)
                        day_budget -= activity.cost
                    else:
                        # Try to find free or cheaper alternative
                        free_alt = self._find_free_alternative(activity)
                        if free_alt and free_alt.cost <= day_budget:
                            adjusted_activities.append(free_alt)
                            day_budget -= free_alt.cost
            
            adjusted_day = DayPlan(
                day_number=day_plan.day_number,
                date=day_plan.date,
                activities=adjusted_activities
            )
            adjusted_itinerary.append(adjusted_day)
            remaining_budget -= adjusted_day.total_cost()
        
        return adjusted_itinerary
    
    def _find_cheaper_alternative(self, activity: Activity, max_cost: float) -> Optional[Activity]:
        """Find a cheaper alternative for an activity"""
        if activity.type == ActivityType.ACCOMMODATION:
            # Try budget tier
            alternatives = self.activity_database["budget"]
            for alt in alternatives:
                if alt.type == ActivityType.ACCOMMODATION and alt.cost <= max_cost:
                    return alt
        return None
    
    def _find_free_alternative(self, activity: Activity) -> Optional[Activity]:
        """Find a free alternative for an activity"""
        free_activities = [
            Activity("Free Walking Tour", ActivityType.SIGHTSEEING, 0, 2, activity.location, "Free alternative"),
            Activity("Public Park", ActivityType.ACTIVITY, 0, 2, activity.location, "Free alternative"),
            Activity("Street Food", ActivityType.FOOD, 5, 1, activity.location, "Budget alternative"),
        ]
        for free_alt in free_activities:
            if free_alt.type == activity.type or (activity.type == ActivityType.SIGHTSEEING and free_alt.type == ActivityType.ACTIVITY):
                return free_alt
        return None
    
    def generate_scenarios(self, constraints: TravelConstraints, num_scenarios: int = 3) -> List[Tuple[List[DayPlan], float]]:
        """
        Generate alternative lower-cost scenarios.
        
        Returns:
            List of tuples (itinerary, total_cost)
        """
        scenarios = []
        
        # Original plan
        original_plan, _ = self.plan_itinerary(constraints)
        original_cost = sum(day.total_cost() for day in original_plan)
        scenarios.append((original_plan, original_cost))
        
        # Generate lower-cost alternatives
        for reduction in [0.8, 0.6, 0.4]:  # 80%, 60%, 40% of original budget
            reduced_constraints = TravelConstraints(
                max_budget=constraints.max_budget * reduction,
                max_days=constraints.max_days,
                destination=constraints.destination,
                start_date=constraints.start_date,
                preferred_activities=constraints.preferred_activities,
                excluded_activities=constraints.excluded_activities
            )
            
            plan, _ = self.plan_itinerary(reduced_constraints)
            adjusted_plan = self.adjust_plan_for_constraints(plan, reduced_constraints)
            total_cost = sum(day.total_cost() for day in adjusted_plan)
            
            scenarios.append((adjusted_plan, total_cost))
        
        # Sort by cost (ascending)
        scenarios.sort(key=lambda x: x[1])
        
        return scenarios[:num_scenarios]
    
    def export_json(self, itinerary: List[DayPlan], constraints: TravelConstraints) -> str:
        """Export itinerary as JSON"""
        output = {
            "constraints": constraints.to_dict(),
            "itinerary": [day.to_dict() for day in itinerary],
            "summary": {
                "total_cost": sum(day.total_cost() for day in itinerary),
                "total_days": len(itinerary),
                "average_daily_cost": sum(day.total_cost() for day in itinerary) / len(itinerary) if itinerary else 0,
                "budget_utilization": (sum(day.total_cost() for day in itinerary) / constraints.max_budget * 100) if constraints.max_budget > 0 else 0
            }
        }
        return json.dumps(output, indent=2)
    
    def export_markdown_table(self, itinerary: List[DayPlan], constraints: TravelConstraints) -> str:
        """Export itinerary as Markdown table with AI insights if available"""
        lines = []
        lines.append("# Travel Itinerary")
        if self.gemini_available:
            lines.append("*Powered by Google Gemini AI*")
        lines.append(f"\n**Destination:** {constraints.destination}")
        lines.append(f"**Start Date:** {constraints.start_date}")
        lines.append(f"**Duration:** {len(itinerary)} days")
        lines.append(f"**Budget:** ${constraints.max_budget:.2f}")
        lines.append("")
        
        # Summary table
        total_cost = sum(day.total_cost() for day in itinerary)
        lines.append("## Summary")
        lines.append("| Metric | Value |")
        lines.append("|--------|-------|")
        lines.append(f"| Total Cost | ${total_cost:.2f} |")
        lines.append(f"| Budget Remaining | ${constraints.max_budget - total_cost:.2f} |")
        lines.append(f"| Budget Utilization | {total_cost / constraints.max_budget * 100:.1f}% |")
        lines.append(f"| Average Daily Cost | ${total_cost / len(itinerary):.2f} |")
        lines.append("")
        
        # AI Insights if available
        if self.gemini_available:
            insights = self._get_gemini_insights(itinerary, constraints)
            if insights:
                lines.append("## AI Insights")
                lines.append("")
                lines.append(insights)
                lines.append("")
        
        # Day-wise itinerary
        lines.append("## Day-wise Itinerary")
        lines.append("")
        
        for day in itinerary:
            lines.append(f"### Day {day.day_number} - {day.date}")
            lines.append("")
            lines.append("| Activity | Type | Cost | Duration | Location |")
            lines.append("|----------|------|------|----------|----------|")
            
            for activity in day.activities:
                lines.append(
                    f"| {activity.name} | {activity.type.value} | "
                    f"${activity.cost:.2f} | {activity.duration_hours}h | {activity.location} |"
                )
            
            lines.append("")
            lines.append(f"**Day Total:** ${day.total_cost():.2f} | **Total Duration:** {day.total_duration():.1f} hours")
            lines.append("")
        
        return "\n".join(lines)

