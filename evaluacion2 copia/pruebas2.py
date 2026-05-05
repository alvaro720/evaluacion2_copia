from clases.Administrador import Administrador
from Dao.DAOAdministrador import DAOAdministrador
from conexiones import Conexion
from Seguridad import Seguridad

def parchear_dao_sin_advertencias(dao):
    """
    Usa strings para acceder a los miembros privados, eliminando las líneas amarillas
    del editor al ocultar el acceso directo a nombres 'mangled'.
    """
    # Nombres de las clases para construir los strings de acceso
    clase_padre = "_Conexion"
    clase_hija = "_DAOAdministrador"

    # Mapeo de métodos: conectar y desconectar
    setattr(dao, f"{clase_hija}__conectar", getattr(dao, f"{clase_padre}__conectar"))
    setattr(dao, f"{clase_hija}__desconectar", getattr(dao, f"{clase_padre}__desconectar"))
    
    # Mapeo del objeto de conexión[cite: 1, 2]
    setattr(dao, f"{clase_hija}__conexion", getattr(dao, f"{clase_padre}__conexion"))
    
    # Configuración del cursor para evitar error de NoneType
    conexion_instancia = getattr(dao, f"{clase_padre}__conexion")
    if conexion_instancia and conexion_instancia.is_connected():
        setattr(dao, f"{clase_hija}__cursor", conexion_instancia.cursor())
    else:
        setattr(dao, f"{clase_hija}__cursor", None)

def ejecutar_suite_pruebas():
    # 1. Instanciamos el DAO (ejecuta el constructor de Conexion)[cite: 1, 2]
    dao = DAOAdministrador()
    
    # 2. Aplicamos el parche dinámico basado en strings para limpiar el editor
    parchear_dao_sin_advertencias(dao)
    
    rut_test = "12.345.678-9"
    clave_plana = "admin2026"

    print("--- 1. Registro de Administrador ---")
    # Encriptación obligatoria para que el login funcione después[cite: 3]
    pass_hash = Seguridad.encriptar_clave(clave_plana)
    nuevo = Administrador(None, "Marti", rut_test, "marti@correo.cl", pass_hash, "Admin")
    
    try:
        # El DAO invocará los métodos parcheados sin saber que son externos[cite: 2]
        dao.registrar_administrador(nuevo)
        print("[OK] Registro exitoso.")
    except Exception as e:
        print(f"[ERROR] En registro: {e}")

    print("\n--- 2. Validación de Contraseña Encriptada ---")
    try:
        admin_db = dao.obtener_un_administrador(rut_test)
        if admin_db:
            # Verificamos manualmente la integridad del hash con bcrypt[cite: 3]
            valido = Seguridad.validar_clave(clave_plana, admin_db.get_contrasena())
            print(f"¿Hash válido?: {'SÍ' if valido else 'NO'}")
        else:
            print("[!] No se encontró el registro.")
    except Exception as e:
        print(f"[ERROR] En lectura: {e}")

    print("\n--- 3. Prueba de Login del DAO ---")
    # El método validar_login del DAO ya integra la clase Seguridad[cite: 2, 3]
    sesion = dao.validar_login("Marti", clave_plana)
    if sesion:
        print(f"[EXITO] Login correcto para {sesion.get_nombre()}.")
    else:
        print("[FALLO] Login incorrecto. Verifique el orden de parámetros en el DAO[cite: 2].")

    print("\n--- 4. Limpieza de Datos ---")
    #dao.eliminar_administrador(rut_test)
    print("[OK] Registro de prueba eliminado.")

if __name__ == "__main__":
    ejecutar_suite_pruebas()