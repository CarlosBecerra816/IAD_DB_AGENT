from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional

class OrmBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)

class UserCreate(BaseModel):
    name: str
    code: str
    email: str

class UserOut(UserCreate, OrmBase):
    id: int
    created_at: datetime

class RoleCreate(BaseModel):
    code: str
    description: str

class RoleOut(RoleCreate, OrmBase):
    id: int
    created_at: datetime

class ClassroomCreate(BaseModel):
    code: str
    description: str

class ClassroomOut(ClassroomCreate, OrmBase):
    id: int
    created_at: datetime

class AgentCreate(BaseModel):
    code: str
    description: str

class AgentOut(AgentCreate, OrmBase):
    id: int
    created_at: datetime

class AgentUpdateCreate(BaseModel):
    agent_id: int
    status: str

class AgentUpdateOut(AgentUpdateCreate, OrmBase):
    id: int
    created_at: datetime

class AccessLogCreate(BaseModel):
    agent_id: int
    classroom_id: int
    user_id: int

class AccessLogOut(AccessLogCreate, OrmBase):
    id: int
    created_at: datetime

class RoleUserCreate(BaseModel):
    role_id: int
    user_id: int

class RoleUserOut(RoleUserCreate, OrmBase):
    id: int
    created_at: datetime

class AccessPermissionCreate(BaseModel):
    user_id: int
    classroom_id: int

class AccessPermissionOut(AccessPermissionCreate, OrmBase):
    id: int
    created_at: datetime