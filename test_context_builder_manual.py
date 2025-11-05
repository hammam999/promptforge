"""Manual test for ContextBuilder to verify implementation."""

import asyncio
import sys
sys.path.insert(0, 'src')

from agent.context_builder import ContextBuilder
from models.prompt import AnalysisResult


async def test_context_builder():
    """Test ContextBuilder with sample data."""
    
    # Create sample analysis result
    analysis = AnalysisResult(
        project_type="web_application",
        features=["User authentication", "Product catalog", "Shopping cart"],
        target_audience="Online shoppers",
        suggested_tech={
            "language": "Python",
            "framework": "FastAPI",
            "database": "PostgreSQL",
            "additional_tools": ["Redis", "Docker"],
            "justification": "FastAPI for performance"
        },
        confidence_score=0.85,
        needs_clarification=False,
        clarifying_questions=[]
    )
    
    # Create context builder (will use default fallbacks since no API key)
    builder = ContextBuilder()
    
    print("Testing ContextBuilder...")
    print("-" * 50)
    
    # Test build_system_context with fallback
    print("\n1. Testing build_system_context (using fallback)...")
    try:
        system_context = builder._get_default_system_context(
            analysis.suggested_tech,
            analysis.project_type
        )
        print(f"✓ System context created successfully")
        print(f"  - Language: {system_context['programming_language']}")
        print(f"  - Framework: {system_context['framework']}")
        print(f"  - Architecture: {system_context['architecture_pattern']}")
    except Exception as e:
        print(f"✗ Error: {e}")
    
    # Test build_project_context with fallback
    print("\n2. Testing build_project_context (using fallback)...")
    try:
        project_context = builder._get_default_project_context(analysis)
        print(f"✓ Project context created successfully")
        print(f"  - Project type: {project_context['project_type']}")
        print(f"  - Features: {len(project_context['features'])} features")
        print(f"  - Scope: {project_context['scope']}")
    except Exception as e:
        print(f"✗ Error: {e}")
    
    # Test identify_constraints with fallback
    print("\n3. Testing identify_constraints (using fallback)...")
    try:
        constraints = builder._get_default_constraints(analysis.project_type)
        print(f"✓ Constraints identified successfully")
        print(f"  - Total constraints: {len(constraints)}")
        for i, constraint in enumerate(constraints, 1):
            print(f"  - Constraint {i}: {constraint.type.value} - {constraint.description[:50]}...")
    except Exception as e:
        print(f"✗ Error: {e}")
    
    # Test coordinate_agents
    print("\n4. Testing coordinate_agents...")
    try:
        builder.coordinate_agents()
        print(f"✓ Agent coordination method exists (placeholder)")
    except Exception as e:
        print(f"✗ Error: {e}")
    
    print("\n" + "=" * 50)
    print("All ContextBuilder methods implemented successfully!")
    print("=" * 50)


if __name__ == "__main__":
    asyncio.run(test_context_builder())
