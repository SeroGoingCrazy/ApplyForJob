from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from typing import List

from apply4job.tools.search_tools import JobSearchTool
from apply4job.utils.config_loader import get_model


@CrewBase
class SearchCrew:
    """Crew for searching and analyzing job listings."""

    agents: List[BaseAgent]
    tasks: List[Task]

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def job_searcher(self) -> Agent:
        return Agent(
            config=self.agents_config["job_searcher"],  # type: ignore[index]
            tools=[JobSearchTool()],
            llm=get_model(),
            verbose=True,
        )

    @agent
    def jd_analyzer(self) -> Agent:
        return Agent(
            config=self.agents_config["jd_analyzer"],  # type: ignore[index]
            llm=get_model(),
            verbose=True,
        )

    @task
    def search_jobs_task(self) -> Task:
        return Task(
            config=self.tasks_config["search_jobs_task"],  # type: ignore[index]
        )

    @task
    def analyze_jobs_task(self) -> Task:
        return Task(
            config=self.tasks_config["analyze_jobs_task"],  # type: ignore[index]
        )

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
