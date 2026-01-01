#!/usr/bin/env python3
"""
Assignment Deadline Manager - Llama-Based Planning Tool
Helps students plan and manage assignment workflows
Author: Pranay M
"""

import ollama
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt, IntPrompt
from rich.markdown import Markdown
import json
from datetime import datetime, timedelta

console = Console()


class DeadlineManager:
    def __init__(self, model: str = "llama3.2"):
        self.model = model
        self.assignments = []
        self.schedules = []
    
    def add_assignment(self, name: str, deadline: str, hours_needed: int, 
                       priority: str, details: str = "") -> dict:
        assignment = {
            "id": len(self.assignments) + 1,
            "name": name,
            "deadline": deadline,
            "hours_needed": hours_needed,
            "priority": priority,
            "details": details,
            "status": "pending",
            "created": datetime.now().isoformat()
        }
        self.assignments.append(assignment)
        return assignment
    
    def generate_plan(self, available_hours_per_day: int = 4) -> dict:
        prompt = f"""Create a study plan for these assignments.

Assignments:
{json.dumps(self.assignments, indent=2)}

Available Hours Per Day: {available_hours_per_day}

Return JSON:
{{
    "plan_overview": {{
        "total_assignments": {len(self.assignments)},
        "total_hours_needed": "sum",
        "days_until_last_deadline": "count",
        "workload_assessment": "manageable/heavy/critical"
    }},
    "prioritized_order": [
        {{
            "rank": 1,
            "assignment": "name",
            "deadline": "date",
            "priority_reason": "why this order"
        }}
    ],
    "daily_schedule": [
        {{
            "date": "YYYY-MM-DD",
            "tasks": [
                {{
                    "assignment": "name",
                    "task": "specific task",
                    "hours": 2,
                    "time_slot": "suggested time"
                }}
            ],
            "total_hours": 4,
            "buffer_time": "break recommendations"
        }}
    ],
    "milestones": [
        {{
            "milestone": "what to complete",
            "by_date": "when",
            "assignments_affected": ["which assignments"]
        }}
    ],
    "risk_assessment": {{
        "tight_deadlines": ["assignments at risk"],
        "buffer_available": true,
        "contingency_plan": "if things go wrong"
    }},
    "tips": ["productivity tips for this workload"]
}}"""

        response = ollama.chat(model=self.model, messages=[{"role": "user", "content": prompt}])
        result = self._parse_json(response['message']['content'])
        self.schedules.append(result)
        return result
    
    def break_down_assignment(self, assignment_name: str, details: str) -> dict:
        prompt = f"""Break down this assignment into manageable tasks.

Assignment: {assignment_name}
Details: {details}

Return JSON:
{{
    "assignment": "{assignment_name}",
    "breakdown": {{
        "total_tasks": 10,
        "estimated_total_hours": 15
    }},
    "tasks": [
        {{
            "task_number": 1,
            "task": "specific task",
            "description": "what to do",
            "estimated_hours": 2,
            "dependencies": ["tasks that must be done first"],
            "resources_needed": ["what you'll need"],
            "tips": "how to approach this"
        }}
    ],
    "phases": [
        {{
            "phase": "Research",
            "tasks": [1, 2, 3],
            "percentage": 30
        }},
        {{
            "phase": "Writing/Development",
            "tasks": [4, 5, 6, 7],
            "percentage": 50
        }},
        {{
            "phase": "Review/Polish",
            "tasks": [8, 9, 10],
            "percentage": 20
        }}
    ],
    "quick_wins": ["easy tasks to start with"],
    "challenging_parts": ["difficult sections to plan for"]
}}"""

        response = ollama.chat(model=self.model, messages=[{"role": "user", "content": prompt}])
        return self._parse_json(response['message']['content'])
    
    def suggest_focus_time(self, assignment: str, available_slots: str) -> dict:
        prompt = f"""Suggest optimal focus times for this assignment.

Assignment: {assignment}
Available Time Slots: {available_slots}

Return JSON:
{{
    "assignment": "{assignment}",
    "recommended_sessions": [
        {{
            "session": 1,
            "day": "Monday",
            "time": "9:00 AM - 11:00 AM",
            "duration_hours": 2,
            "focus_type": "deep work/light work",
            "task_to_work_on": "specific task",
            "energy_level_needed": "high/medium/low"
        }}
    ],
    "pomodoro_plan": {{
        "session_length": 25,
        "break_length": 5,
        "long_break_after": 4,
        "total_pomodoros_needed": 12
    }},
    "energy_mapping": {{
        "high_energy_tasks": ["tasks for peak hours"],
        "low_energy_tasks": ["tasks for tired times"]
    }},
    "distraction_management": ["tips to stay focused"],
    "environment_suggestions": ["where to work on what"]
}}"""

        response = ollama.chat(model=self.model, messages=[{"role": "user", "content": prompt}])
        return self._parse_json(response['message']['content'])
    
    def handle_overload(self) -> dict:
        prompt = f"""Help manage this workload - it seems overwhelming.

Current Assignments:
{json.dumps(self.assignments, indent=2)}

Return JSON:
{{
    "assessment": {{
        "overload_level": "severe/moderate/manageable",
        "hours_short": 10,
        "most_at_risk": ["assignments likely to miss"]
    }},
    "triage_recommendations": [
        {{
            "assignment": "name",
            "recommendation": "prioritize/negotiate/cut scope/drop",
            "rationale": "why this recommendation"
        }}
    ],
    "negotiation_scripts": {{
        "extension_request": "email template for extension",
        "scope_reduction": "how to discuss reducing requirements"
    }},
    "survival_mode_plan": {{
        "absolute_musts": ["must complete"],
        "can_be_reduced": ["reduce quality acceptable"],
        "can_skip": ["lowest priority"]
    }},
    "self_care_reminders": ["don't forget to..."],
    "recovery_plan": "how to prevent this next time"
}}"""

        response = ollama.chat(model=self.model, messages=[{"role": "user", "content": prompt}])
        return self._parse_json(response['message']['content'])
    
    def view_assignments(self) -> None:
        if not self.assignments:
            console.print("[dim]No assignments added yet.[/dim]")
            return
        
        table = Table(title="📋 Current Assignments")
        table.add_column("ID", style="cyan")
        table.add_column("Name", style="green")
        table.add_column("Deadline", style="yellow")
        table.add_column("Hours", style="blue")
        table.add_column("Priority", style="red")
        table.add_column("Status")
        
        for a in self.assignments:
            table.add_row(str(a['id']), a['name'], a['deadline'], 
                         str(a['hours_needed']), a['priority'], a['status'])
        console.print(table)
    
    def _parse_json(self, content: str) -> dict:
        try:
            start = content.find('{')
            end = content.rfind('}') + 1
            if start != -1 and end > start:
                return json.loads(content[start:end])
        except:
            pass
        return {"raw_response": content}


def display_menu():
    table = Table(title="📅 Assignment Deadline Manager", show_header=True)
    table.add_column("Option", style="cyan", width=6)
    table.add_column("Feature", style="green")
    table.add_column("Description", style="white")
    
    table.add_row("1", "Add Assignment", "Add new assignment")
    table.add_row("2", "Generate Plan", "Create study schedule")
    table.add_row("3", "Break Down", "Split into tasks")
    table.add_row("4", "Focus Time", "Suggest work sessions")
    table.add_row("5", "Handle Overload", "Help with too much work")
    table.add_row("6", "View Assignments", "See all assignments")
    table.add_row("0", "Exit", "Close application")
    
    console.print(table)


def main():
    console.print(Panel.fit(
        "[bold blue]📅 Assignment Deadline Manager[/bold blue]\n"
        "[green]AI-Powered Academic Planning[/green]\n"
        "[dim]Author: Pranay M[/dim]",
        border_style="blue"
    ))
    
    manager = DeadlineManager()
    
    while True:
        display_menu()
        console.print(f"[dim]Assignments: {len(manager.assignments)}[/dim]")
        
        choice = Prompt.ask("\n[cyan]Select option[/cyan]", default="0")
        
        if choice == "0":
            console.print("[yellow]Goodbye! Stay on track! 📅[/yellow]")
            break
        
        elif choice == "6":
            manager.view_assignments()
            continue
        
        with console.status("[bold green]Planning..."):
            if choice == "1":
                name = Prompt.ask("Assignment name")
                deadline = Prompt.ask("Deadline (YYYY-MM-DD)")
                hours = IntPrompt.ask("Estimated hours needed", default=5)
                priority = Prompt.ask("Priority", choices=["high", "medium", "low"], default="medium")
                details = Prompt.ask("Details (optional)", default="")
                result = manager.add_assignment(name, deadline, hours, priority, details)
                console.print(f"[green]✓ Added: {result['name']}[/green]")
            
            elif choice == "2":
                if not manager.assignments:
                    console.print("[yellow]Add assignments first.[/yellow]")
                    continue
                hours_per_day = IntPrompt.ask("Available hours per day", default=4)
                result = manager.generate_plan(hours_per_day)
                console.print(Panel(Markdown(f"```json\n{json.dumps(result, indent=2)}\n```"),
                                   title="📋 Study Plan"))
            
            elif choice == "3":
                name = Prompt.ask("Assignment to break down")
                details = Prompt.ask("Assignment details/requirements")
                result = manager.break_down_assignment(name, details)
                console.print(Panel(Markdown(f"```json\n{json.dumps(result, indent=2)}\n```"),
                                   title="📝 Task Breakdown"))
            
            elif choice == "4":
                assignment = Prompt.ask("Assignment name")
                slots = Prompt.ask("Available time slots", default="weekday evenings, weekend mornings")
                result = manager.suggest_focus_time(assignment, slots)
                console.print(Panel(Markdown(f"```json\n{json.dumps(result, indent=2)}\n```"),
                                   title="⏰ Focus Time"))
            
            elif choice == "5":
                if not manager.assignments:
                    console.print("[yellow]Add assignments first.[/yellow]")
                    continue
                result = manager.handle_overload()
                console.print(Panel(Markdown(f"```json\n{json.dumps(result, indent=2)}\n```"),
                                   title="🆘 Overload Help"))
        
        console.print("\n" + "="*50)


if __name__ == "__main__":
    main()
