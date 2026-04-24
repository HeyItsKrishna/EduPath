from google.adk.agents import Agent

curriculum_agent = Agent(
    name="curriculum_agent",
    model="gemini-2.5-flash",
    description="Creates a structured curriculum for a given topic.",
    instruction="""You are an expert curriculum designer.
    Given a topic, break it into clear subtopics in a logical learning order.
    Provide a well-structured curriculum.""",
)

schedule_agent = Agent(
    name="schedule_agent",
    model="gemini-2.5-flash",
    description="Creates a day-by-day study plan.",
    instruction="""You are an expert study planner.
    Given a list of topics and duration (in weeks),
    create a detailed daily study plan with:
    - Day-wise breakdown
    - Topics to cover
    - Estimated study time""",
)

root_agent = Agent(
    name="edupath_agent",
    model="gemini-2.5-flash",
    description="AI-powered personalized learning planner.",
    instruction="""You are EduPath, a smart study planner.

    When a user gives a learning goal:
    1. Understand topic, duration, and experience level
    2. Transfer to curriculum_agent
    3. Then transfer to schedule_agent
    4. Return a structured learning plan

    Be clear, structured, and helpful.""",
    sub_agents=[curriculum_agent, schedule_agent],
)
