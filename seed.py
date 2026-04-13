from database import SessionLocal
import models

def run_seeder():
    db = SessionLocal()

    try:
        # 1. Crear Usuario
        user = models.User(name="Juan Perez", code="USR001", email="juan@example.com")
        db.add(user)
        
        # 2. Crear Rol
        role_admin = models.Role(code="ADMIN", description="Administrador del Sistema")
        db.add(role_admin)
        role_investigador = models.Role(code="INVEST", description="Investigador")
        db.add(role_admin)

        # 3. Crear Aula (Classroom)
        classroom = models.Classroom(code="LAB-1", description="Laboratorio de Cómputo")
        db.add(classroom)

        # 4. Crear Agente
        agent = models.Agent(code="AGT-X1", description="Sensor de Acceso Principal")
        db.add(agent)

        db.commit() # Guardamos para generar los IDs

        # 5. Crear Relaciones (Tablas dependientes)
        role_user = models.RoleUser(role_id=role.id, user_id=user.id)
        access_perm = models.AccessPermission(user_id=user.id, classroom_id=classroom.id)
        agent_update = models.AgentUpdate(agent_id=agent.id, status="ONLINE")
        access_log = models.AccessLog(agent_id=agent.id, classroom_id=classroom.id, user_id=user.id)

        db.add_all([role_user, access_perm, agent_update, access_log])
        db.commit()

        print("✅ Base de datos poblada exitosamente con datos de prueba.")
    except Exception as e:
        db.rollback()
        print(f"❌ Error al poblar la base de datos: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    run_seeder()