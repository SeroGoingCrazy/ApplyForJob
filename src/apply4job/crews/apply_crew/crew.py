from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from typing import List

from apply4job.tools.apply_tools import EmailApplyTool
from apply4job.tools.db_tools import RecordApplicationTool, CheckDuplicateTool, ListApplicationsTool
from apply4job.utils.config_loader import get_model


@CrewBase
class ApplyCrew:
    """Crew for executing job applications."""

    agents: List[BaseAgent]
    tasks: List[Task]

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def application_strategist(self) -> Agent:
        return Agent(
            config=self.agents_config["application_strategist"],  # type: ignore[index]
            tools=[CheckDuplicateTool(), ListApplicationsTool()],
            llm=get_model(),
            verbose=True,
        )

    @agent
    def applicant(self) -> Agent:
        return Agent(
            config=self.agents_config["applicant"],  # type: ignore[index]
            tools=[EmailApplyTool(), RecordApplicationTool()],
            llm=get_model(),
            verbose=True,
        )

    @task
    def plan_application_task(self) -> Task:
        return Task(
            config=self.tasks_config["plan_application_task"],  # type: ignore[index]
        )

    @task
    def execute_application_task(self) -> Task:
        return Task(
            config=self.tasks_config["execute_application_task"],  # type: ignore[index]
        )

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
