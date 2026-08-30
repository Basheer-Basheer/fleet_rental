from typing import Protocol, TypeVar, Generic, runtime_checkable
from src.protocols.identifiable import Identifiable

T = TypeVar("T",bound=Identifiable)


@runtime_checkable
class Repository(Protocol,Generic[T]):
    def add(self,obj: T) -> T:
        ...    
    
    def get(self,id: str)-> T | None:
        ...
    
    def get_all(self)-> list[T]:
        ...
    
    def remove(self, id:str)-> bool:
        ...
        
    def update(self, id:str, new_obj:T) -> T :
        ...