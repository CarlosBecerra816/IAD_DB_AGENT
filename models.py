from datetime import datetime
from sqlalchemy import (
    String,
    Integer,
    ForeignKey,
    DateTime,Text,
    func
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    code: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.current_timestamp()
    )

    roles = relationship("RoleUser", back_populates="user")
    access_logs = relationship("AccessLog", back_populates="user")
    access_permissions = relationship("AccessPermission", back_populates="user")


class Role(Base):
    __tablename__ = "roles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    code: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(String(100), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.current_timestamp()
    )

    users = relationship("RoleUser", back_populates="role")


class Classroom(Base):
    __tablename__ = "classrooms"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    code: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(String(100), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.current_timestamp()
    )

    access_logs = relationship("AccessLog", back_populates="classroom")
    access_permissions = relationship("AccessPermission", back_populates="classroom")


class Agent(Base):
    __tablename__ = "agents"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    code: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(String(100), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.current_timestamp()
    )

    updates = relationship("AgentUpdate", back_populates="agent")
    access_logs = relationship("AccessLog", back_populates="agent")


class AgentUpdate(Base):
    __tablename__ = "agent_updates"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    agent_id: Mapped[int] = mapped_column(
        ForeignKey("agents.id", name="fk_agent_agent_updates")
    )
    status: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.current_timestamp()
    )

    agent = relationship("Agent", back_populates="updates")


class AccessLog(Base):
    __tablename__ = "access_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    agent_id: Mapped[int] = mapped_column(
        ForeignKey("agents.id", name="fk_agent_access_logs")
    )
    classroom_id: Mapped[int] = mapped_column(
        ForeignKey("classrooms.id", name="fk_classroom_access_logs")
    )
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", name="fk_user_access_logs")
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.current_timestamp()
    )

    agent = relationship("Agent", back_populates="access_logs")
    classroom = relationship("Classroom", back_populates="access_logs")
    user = relationship("User", back_populates="access_logs")


class RoleUser(Base):
    __tablename__ = "role_users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    role_id: Mapped[int] = mapped_column(
        ForeignKey("roles.id", name="fk_role_role_users")
    )
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", name="fk_user_role_users")
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.current_timestamp()
    )

    role = relationship("Role", back_populates="users")
    user = relationship("User", back_populates="roles")


class AccessPermission(Base):
    __tablename__ = "access_permissions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", name="fk_user_access_permissions")
    )
    classroom_id: Mapped[int] = mapped_column(
        ForeignKey("classrooms.id", name="fk_classroom_access_permissions")
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.current_timestamp()
    )

    user = relationship("User", back_populates="access_permissions")
    classroom = relationship("Classroom", back_populates="access_permissions")