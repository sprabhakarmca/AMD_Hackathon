from abc import ABC, abstractmethod
from typing import Optional
from src.data.models import UserEvent, SessionState, Intervention, InterventionContext


class BaseIntervention(ABC):
    @abstractmethod
    async def evaluate(self, event: UserEvent, session: SessionState) -> Optional[Intervention]:
        pass

    @abstractmethod
    def flow_type(self) -> str:
        pass
