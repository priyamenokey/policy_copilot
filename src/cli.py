"""CLI interface for testing the copilot."""

import json
import sys
from src.copilot import get_copilot
from src.logger import logger


def print_separator(title: str = ""):
    """Print a visual separator."""
    if title:
        print(f"\n{'='*60}")
        print(f"  {title}")
        print(f"{'='*60}\n")
    else:
        print(f"\n{'-'*60}\n")


def format_response(response: dict) -> str:
    """Format response for display."""
    if response.get("status") == "blocked":
        return f"⛔ Request blocked: {response.get('reason')}"
    
    elif response.get("status") == "no_match":
        return f"❌ {response.get('message')}\nSuggestions: {response.get('suggestions')}"
    
    elif response.get("status") == "success":
        output = []
        
        if response.get("answer"):
            output.append(f"✅ Answer:\n{response['answer']}")
        
        if response.get("citations"):
            output.append("\n📚 Citations:")
            for citation in response["citations"]:
                output.append(f"  • {citation['title']} (v{citation['version']})")
        
        if response.get("incident_analysis"):
            output.append(f"\n🚨 Incident Analysis:\n{json.dumps(response['incident_analysis'], indent=2)}")
        
        if response.get("analysis_workflow"):
            output.append(f"\n🔄 Analysis Workflow: {', '.join(response['analysis_workflow'].keys())}")
        
        output.append(f"\n📌 Trace ID: {response.get('trace_id', 'N/A')}")
        return "\n".join(output)
    
    else:
        return f"Error: {response.get('error_detail', 'Unknown error')}\n📌 Trace ID: {response.get('trace_id')}"


def main():
    """Main CLI interface."""
    print_separator("Policy & Incident Copilot - CLI Interface")
    
    copilot = get_copilot()
    
    print("Commands:")
    print("  'q' - Ask a policy question")
    print("  'i' - Report an incident")
    print("  'health' - Check copilot health")
    print("  'exit' - Exit")
    print()
    
    while True:
        try:
            command = input("Enter command: ").strip().lower()
            
            if command == "exit":
                print("\n👋 Goodbye!")
                break
            
            elif command == "health":
                health = copilot.health_check()
                print(f"Status: {health['status']}")
                print(f"Version: {health['version']}")
                print("Supported request types:")
                for endpoint, desc in health['endpoints'].items():
                    print(f"  • {endpoint}: {desc}")
            
            elif command == "q":
                print("\n💬 Enter your policy question (or 'back' to return):")
                question = input().strip()
                if question.lower() != "back":
                    print("\n🤖 Processing...")
                    result = copilot.process_user_input(question)
                    print_separator("Response")
                    print(format_response(result))
            
            elif command == "i":
                print("\n📋 Describe the incident (paste logs/symptoms, or 'back' to return):")
                incident = input().strip()
                if incident.lower() != "back":
                    print("\n🤖 Processing incident triage...")
                    result = copilot.process_user_input(incident, override_mode="multi")
                    print_separator("Incident Analysis")
                    print(format_response(result))
            
            else:
                print("Unknown command. Try 'q', 'i', 'health', or 'exit'.")
        
        except KeyboardInterrupt:
            print("\n\n👋 Interrupted. Goodbye!")
            break
        except Exception as e:
            logger.error(f"CLI error: {e}")
            print(f"❌ Error: {e}")


if __name__ == "__main__":
    main()
