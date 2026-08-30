from uuid import UUID
from src.protocols.repository import Repository
from typing import Generic, TypeVar
from src.protocols.identifiable import Identifiable

T = TypeVar("T",bound=Identifiable)

class InMemoryRepository(Generic[T]):
    def __init__(self) -> None:
        self.items : list[T] = []
        
        
    def add(self,obj : T) -> T:
        self.items.append(obj) 
        return obj
    
    def get(self,id: str) -> T | None:
        try:
            converted_id = UUID(id)
        except ValueError:
            raise ValueError("Please insert a valid UUID .. ")

        for item in self.items:
            if item.id == converted_id:
                return item
        return None
    
    def get_all(self) -> list[T]:
        return self.items
    
    
    def remove(self, id:str) -> bool:
        try:
            converted_id = UUID(id)
        except ValueError:
            raise ValueError("Please insert a valid UUID .. ")
       
        for item in self.items:
            if item.id == converted_id:
                self.items.remove(item)
                return True
        return False
    
    def update(self, id: str, new_obj: T) -> T:
        item = self.get(id)

        if item is None:
            raise ValueError("Object not found")

        index = self.items.index(item)
        self.items[index] = new_obj

        return new_obj
        
        

inmemo : Repository = InMemoryRepository()

