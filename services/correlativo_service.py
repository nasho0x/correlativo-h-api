from repositories.correlativo_repository import (
    obtener_correlativo_por_rut,
    obtener_ultimo_numero_con_bloqueo,
    insertar_correlativo,
    actualizar_control_folio,
    registrar_error
)


def format_h(numero):
    return f"H{numero:09d}"


def validar_payload(data):
    required_fields = ["nombre", "apellido", "rut_sin_dv", "dv"]

    for field in required_fields:
        if field not in data:
            return False, f"Falta el campo: {field}"

    if not isinstance(data["nombre"], str) or not data["nombre"].strip():
        return False, "nombre inválido"

    if not isinstance(data["apellido"], str) or not data["apellido"].strip():
        return False, "apellido inválido"

    if not isinstance(data["rut_sin_dv"], int) or data["rut_sin_dv"] <= 0:
        return False, "rut_sin_dv inválido"

    if not isinstance(data["dv"], str) or len(data["dv"].strip()) != 1:
        return False, "dv inválido"

    return True, None


def procesar_correlativo(request):
    conn = None

    try:
        data = request.get_json(silent=True)

        if not data:
            return {"cod": 400, "desc": "Body JSON inválido o vacío"}, 400

        valido, error = validar_payload(data)
        if not valido:
            return {"cod": 400, "desc": error}, 400

        from db.postgres import get_connection
        conn = get_connection()

        try:
            with conn:
                existente = obtener_correlativo_por_rut(conn, data["rut_sin_dv"])

                if existente:
                    correlativo_h, nombre_db, apellido_db, dv_db = existente

                    return {
                        "cod": 200,
                        "desc": "RUT ya existe",
                        "data": {
                            "nombre": nombre_db,
                            "apellido": apellido_db,
                            "rut_sin_dv": data["rut_sin_dv"],
                            "dv": dv_db,
                            "correlativo_h": correlativo_h
                        }
                    }, 200

                row = obtener_ultimo_numero_con_bloqueo(conn)

                if not row:
                    raise Exception("No existe configuración en control_folios para tipo_folio = 'H'")

                ultimo_numero = row[0]
                nuevo_numero = ultimo_numero + 1
                nuevo_h = format_h(nuevo_numero)

                nombre = data["nombre"].strip().upper()
                apellido = data["apellido"].strip().upper()
                rut_sin_dv = data["rut_sin_dv"]
                dv = data["dv"].strip().upper()

                insertar_correlativo(
                    conn=conn,
                    nombre=nombre,
                    apellido=apellido,
                    rut_sin_dv=rut_sin_dv,
                    dv=dv,
                    correlativo_h=nuevo_h,
                    usuario="cloud_function"
                )

                actualizar_control_folio(
                    conn=conn,
                    nuevo_numero=nuevo_numero,
                    usuario="cloud_function"
                )

                return {
                    "cod": 201,
                    "desc": "Correlativo creado",
                    "data": {
                        "nombre": nombre,
                        "apellido": apellido,
                        "rut_sin_dv": rut_sin_dv,
                        "dv": dv,
                        "correlativo_h": nuevo_h
                    }
                }, 201

        except Exception as e:
            try:
                registrar_error(
                    conn=conn,
                    payload=data,
                    mensaje_error="Error al generar o consultar correlativo",
                    detalle_error=str(e),
                    usuario="cloud_function",
                    origen="correlativo"
                )
                conn.commit()
            except Exception:
                pass

            return {
                "cod": 500,
                "desc": "Error interno",
                "error": str(e)
            }, 500

    except Exception as e:
        return {
            "cod": 500,
            "desc": "Error no controlado",
            "error": str(e)
        }, 500

    finally:
        if conn:
            conn.close()
