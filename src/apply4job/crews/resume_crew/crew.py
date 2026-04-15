from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from typing import List

from apply4job.tools.resume_tools import ResumeReadTool, ResumeWriteTool, CoverLetterWriteTool
from apply4job.utils.config_loader import get_model


@CrewBase
class ResumeCrew:
    """Crew for analyzing job fit and tailoring resumes."""

    agents: List[BaseAgent]
    tasks: List[Task]

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def resume_analyst(self) -> Agent:
        return Agent(
            config=self.agents_config["resume_analyst"],  # type: ignore[index]
            tools=[ResumeReadTool()],
            llm=get_model(),
            verbose=True,
        )

    @agent
    def resume_writer(self) -> Agent:
        return Agent(
            config=self.agents_config["resume_writer"],  # type: ignore[index]
            tools=[ResumeReadTool(), ResumeWriteTool()],
            llm=get_model(),
            verbose=True,
        )

    @agent
    def cover_letter_writer(self) -> Agent:
        return Agent(
            config=self.agents_config["cover_letter_writer"],  # type: ignore[index]
            tools=[CoverLetterWriteTool()],
            llm=get_model(),
            verbose=True,
        )

    @task
    def analyze_match_task(self) -> Task:
        return Task(
            config=self.tasks_config["analyze_match_task"],  # type: ignore[index]
        )

    @task
    def tailor_resume_task(self) -> Task:
        return Task(
            config=self.tasks_config["tailor_resume_task"],  # type: ignore[index]
        )

    @task
    def write_cover_letter_task(self) -> Task:
        return Task(
            config=self.tasks_config["write_cover_letter_task"],  # type: ignore[index]
        )

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
